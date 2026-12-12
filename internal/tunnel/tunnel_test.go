package tunnel

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestWhy(t *testing.T) {
	p := filepath.Join(t.TempDir(), "log")
	if err := os.WriteFile(p, []byte("INF Starting tunnel\n2026 ERR error=\"tunnel respawn not found\"\n"), 0o600); err != nil {
		t.Fatal(err)
	}
	if w := Why(p, "respawn"); !strings.Contains(w, "not found") || !strings.Contains(w, "cloudflared tunnel create respawn") {
		t.Fatalf("why: %s", w)
	}
}
