// Package tunnel runs a Cloudflare Tunnel (cloudflared) to the audience copy, so the room
// joins from any network at the presentation's public address instead of this computer's.
//
// One-time setup, outside respawn: cloudflared tunnel login; cloudflared tunnel create <name>;
// cloudflared tunnel route dns <name> <host>.
package tunnel

import (
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"time"
)

// Tunnel is a running cloudflared.
type Tunnel struct {
	cmd  *exec.Cmd
	conf string
	Log  string // cloudflared's own log
	done chan error
}

// Start runs the named tunnel, routing host to the local port.
func Start(name, host string, port int) (*Tunnel, error) {
	bin, err := exec.LookPath("cloudflared")
	if err != nil {
		return nil, errors.New("--tunnel needs cloudflared (brew install cloudflared) and a tunnel set up once: see respawn's README")
	}
	conf, err := os.CreateTemp("", "respawn-tunnel-*.yml")
	if err != nil {
		return nil, err
	}
	fmt.Fprintf(conf, "ingress:\n  - hostname: %s\n    service: http://localhost:%d\n  - service: http_status:404\n", host, port)
	conf.Close()
	logPath := filepath.Join(os.TempDir(), "respawn-tunnel-"+name+".log")
	logf, err := os.Create(logPath)
	if err != nil {
		os.Remove(conf.Name())
		return nil, err
	}
	cmd := exec.Command(bin, "tunnel", "--no-autoupdate", "--config", conf.Name(), "run", name)
	cmd.Stdout, cmd.Stderr = logf, logf
	if err := cmd.Start(); err != nil {
		logf.Close()
		os.Remove(conf.Name())
		return nil, err
	}
	t := &Tunnel{cmd: cmd, conf: conf.Name(), Log: logPath, done: make(chan error, 1)}
	go func() { t.done <- cmd.Wait(); logf.Close() }()
	// Wait until Cloudflare has the connection, or cloudflared gives up (a tunnel that does not
	// exist, missing credentials, no network): then say why, from its own log.
	deadline := time.After(20 * time.Second)
	tick := time.NewTicker(250 * time.Millisecond)
	defer tick.Stop()
	for {
		select {
		case err := <-t.done:
			t.done <- err
			os.Remove(t.conf)
			return nil, fmt.Errorf("cloudflared stopped (%v)%s\nlog: %s", err, Why(logPath, name), logPath)
		case <-deadline:
			return t, nil // still trying: let it run, the log tells the rest
		case <-tick.C:
			if b, _ := os.ReadFile(logPath); strings.Contains(string(b), "Registered tunnel connection") {
				return t, nil
			}
		}
	}
}

// Why reads cloudflared's log for the reason it stopped, with a hint for the usual ones.
func Why(logPath, name string) string {
	b, _ := os.ReadFile(logPath)
	log := string(b)
	var last string
	for _, line := range strings.Split(log, "\n") {
		if strings.Contains(line, " ERR ") || strings.Contains(line, "error") || strings.Contains(line, "failed") {
			last = strings.TrimSpace(line)
		}
	}
	hint := ""
	switch {
	case strings.Contains(log, "not found"):
		hint = fmt.Sprintf("there is no tunnel %q on this Cloudflare account: cloudflared tunnel create %s, then cloudflared tunnel route dns %s <host>", name, name, name)
	case strings.Contains(log, "credentials file") || strings.Contains(log, "Cannot determine default origin certificate"):
		hint = fmt.Sprintf("cloudflared has no credentials for %q on this computer: cloudflared tunnel login (once), and the tunnel must have been created from this account", name)
	}
	out := ""
	if last != "" {
		out += "\n  " + last
	}
	if hint != "" {
		out += "\n  " + hint
	}
	return out
}

// Wait returns when cloudflared stops.
func (t *Tunnel) Wait() error {
	err := <-t.done
	t.done <- err
	return err
}

// Stop ends cloudflared.
func (t *Tunnel) Stop() {
	if t.cmd.Process != nil {
		_ = t.cmd.Process.Signal(os.Interrupt)
		select {
		case err := <-t.done:
			t.done <- err
		case <-time.After(3 * time.Second):
			_ = t.cmd.Process.Kill()
		}
	}
	os.Remove(t.conf)
}
