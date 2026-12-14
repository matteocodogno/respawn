<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="branding/respawn-logo-dark.svg">
    <img src="branding/respawn-logo-light.svg" alt="respawn" width="440">
  </picture>
</h1>

Comic-book slide decks as code: write them in Markdown, present them with live terminals,
and run the room with polls, questions, breaks, exercises and a follow-along audience copy.

One binary, no runtime to install. Slides are Markdown files in a git repository, so you
review them, diff them and ship them like code.

- **Markdown with components**: cards, steps, flows, tables, bars, stats, code, commands,
  Mermaid diagrams, prompts, reveals, splash screens. Raw HTML when you need it.
- **Several decks from one source**: a short talk and a full workshop share the same slides;
  `decks:` and `variants:` decide what goes where.
- **Live terminals** on lab slides, in the presentation's workspace, with the slide's commands
  already in the shell history.
- **Presenter tools**: speaker notes window with previous and next slide, search, timers,
  coffee and lunch breaks, sticky notes, sound effects, Halloween and Christmas editions, PDF
  export (16:9, one slide per page, no margins, no print dialog).
- **The notes window is a remote**: with the deck full screen on the projector and the notes
  on your screen, the deck's keys pressed in the notes, and clicks on its current slide (a
  shot, a spinner, a coin, a button), happen on the projector. Arrows, space, `a` and `s`
  stay the notes' own; Shift+F still needs the projector's window (browsers want a real
  click or key there to go full screen).
- **The room**: `--audience` serves a read-only copy of the deck on your network. People join
  with a session code (or a QR code), follow your slide, answer polls, send questions, see
  breaks and exercises. They never get ahead of you, never see notes or terminals.
  `--tunnel` does the same through a Cloudflare Tunnel, for any network.
- **Live quiz**: multiple-choice questions written on the slides, answered on the phones
  against the clock, with points for speed, penalties, jokers and a leaderboard.
- **Themes**: the comic-book look by default, `clean` for calmer rooms, `welld`, `pixel`, or your own theme
  as one CSS file of design tokens.

**Website: [matteocodogno.github.io/respawn](https://matteocodogno.github.io/respawn/)**, with a
one-minute animated tour.

respawn started as the slide system of the [AI4Dev](https://ai4dev.dev) course and is a fork
of David Gageot's [demoit](https://github.com/dgageot/demoit).

## Install

```sh
brew tap matteocodogno/respawn https://github.com/matteocodogno/respawn
brew install matteocodogno/respawn/respawn
```

Update with `brew upgrade respawn`. With Go 1.25+ instead:
`go install github.com/matteocodogno/respawn/cmd/respawn@latest`.

The PDF export needs Chrome, Chromium, Brave or Edge (`RESPAWN_CHROME=/path/to/browser`
picks one by hand). `--tunnel` needs `cloudflared` (`brew install cloudflared`).

## Quick start

```sh
respawn new my-talk          # a copy of the showcase, to read and to change
cd my-talk
respawn serve --dev          # http://localhost:8888, reloads while you edit
```

Press `?` in the deck for every shortcut. The main ones:

| Key | | Key | |
| --- | --- | --- | --- |
| `→` `←` `Space` | next / previous slide | `j` | QR code to join (with `--audience`) |
| `/` `f` | search the slides | `l` | hold the room on its slide / release |
| `s` | speaker notes window | `q` | poll |
| `t` | terminal full screen | `Enter` | quiz slide: start, close, leaderboard |
| `m` | timer | `k` | quiz leaderboard (the whole game) |
| `c` `p` | coffee / lunch break | `x` | exercise catalog |
| `n` | sticky note | `a` | questions from the room |
| `e` | export to PDF | `w` | Halloween edition |
| `Shift+F` | full screen, across slides | `g` | click effect: shoot / spinner / coin / nothing |
| `Shift+W` | Christmas edition | `h` | the theme's (or `gif:`) animation |

| Command | What it does |
| --- | --- |
| `respawn new <folder>` | a new presentation |
| `respawn serve [deck]` | present a deck (`--port`, `--dev`, `--audience`, `--tunnel`, `--resume`, `--session CODE`, `--live N`) |
| `respawn build [--out dir]` | build every deck and report errors with file and line; `--out` writes the result |
| `respawn pdf [deck] --from N --to M [--out file.pdf] [--mode text]` | a range of slides as a PDF (default: `~/Downloads`, named after the module). The default `exact` mode is a picture of each slide as the browser shows it; `text` is lighter, with selectable text, but the print engine draws some effects differently |
| `respawn version` | |

Every command works on the presentation in the current folder; `--dir` picks another one.

## A presentation

```
my-talk/
├── respawn.yaml        # settings
├── slides/             # *.md, read in name order: 00-cover.md, 01-basics.md...
├── assets/             # optional: images/, media/, or any built-in file to override
│   └── images/logo.png #   -> /images/logo.png
├── workspace/          # where the live terminals open
└── .respawn/           # session, polls and questions of the audience copy (gitignore it)
```

### respawn.yaml

```yaml
respawn: ">=0.1"                 # the respawn versions this presentation needs
title: My Talk
brand: "MY TALK // FIELD MANUAL" # footer of every slide
lang: en                         # <html lang>, clock format of the breaks
namespace: mytalk                # prefix of what the deck keeps in the browser
theme: clean                     # the look, see "Themes" (default: borderlands)

decks:                           # default: one deck called "main" on 8888
  - {name: talk, label: TALK, port: 8888}
  - {name: workshop, label: WORKSHOP, port: 8889}
# the audience copy of a deck is on its port + 2: keep decks two ports apart from each other's

cover:
  scribbles: ["slides are code", "commit before you present!"]
  press: "PRESS START →"

labs:
  kickers: '^\s*(lab|demo)'      # kickers of slides with a live terminal
  hands_on: '^\s*(exercise)'     # ...and these, when they show a command
  folder: workspace              # where the terminals open

catalog:
  kickers: '^\s*(recap|recall|conclusion)'  # slides that go to the exercise catalog ("x")
  primary: workshop              # when an exercise is in several decks, this version wins

footer: {intro: INTRO}           # footer chip before the first module
accents: [yellow, cyan, magenta, green, orange, purple, blue, pink]  # one per module
history: [git status]            # extra commands in the terminals' history
gif: media/party.gif             # "h" in the deck: a gif from assets/
click: spinner                   # a click on a slide: shoot, spinner, coin or none (default: the theme's)
strings:                         # text shown to the room, see below
  break.coffee.sub: Pausa caffè

quiz: {time: 15, points: 1000, penalty: 250, jokers: 2}  # the live quiz, see "Live quiz"

tunnel: {name: mytalk-live, host: live.example.dev}
```

`strings` overrides the room-facing text of the runtime: `break.coffee.title`,
`break.coffee.sub`, `break.coffee.minutes`, `break.lunch.title`, `break.lunch.sub`,
`break.lunch.minutes`, `break.back` ("Back at"), `break.paused` ("Paused").

## Slides

A slide is a YAML header between `---` lines, then a Markdown body. The next `---` header
starts the next slide.

````markdown
---
title: Cards, steps, flows
kicker: Components_
decks: [workshop]          # only in these decks (default: all)
timer: 5 MIN               # a timer badge; click it (or "m") to start
notes: What you say. The notes window ("s") shows it.
---

Plain **Markdown** paragraphs and lists.

::: cards cols=3
- icon: bolt               # a Material Symbols name
  label: Fast
  title: Write in Markdown
  text: The slides build in milliseconds.
:::
````

### Header keys

| Key | Meaning |
| --- | --- |
| `title`, `kicker`, `sub`, `lead` | the slide's texts (Markdown inline) |
| `layout` | `content` (default), `cover`, `module` (a module opener: `num: MODULE 01_`), `part`, `statement` |
| `decks` | the decks that show this slide |
| `variants` | per-deck overrides: `variants: {workshop: {kicker: Workshop, body: "..."}}` |
| `center` | center the body |
| `timer` | timer badge |
| `term` | `true`/`false` to force the live terminal, or a folder |
| `catalog`, `exercise`, `generic` | exercise catalog: force in or out, group consecutive slides as steps of one exercise, or mark as fitting after any module |
| `sid` | stable id (sticky notes are keyed by it); default from the title |
| `notes` | speaker notes |

### Body blocks

- Paragraphs and `- ` / `1. ` lists, with `` `code` ``, `**bold**`, `*italic*`.
- Code: ```` ```kotlin title="Main.kt" size=sm scroll nolig ````.
- A command line: ```` ```cmd ```` (on a lab slide it also goes to the terminal history),
  ```` ```cmd noprompt ````.
- A diagram: ```` ```mermaid ````.
- Components: `::: name params` ... `:::`. The closing fence is the same number of colons,
  alone on its line. A component that holds components uses more colons (`:::: cols`).

| Component | Content |
| --- | --- |
| `p`, `lead`, `small`, `label` | text |
| `callout icon=... tone=...` | text; tones: `primary`, `secondary`, `tertiary`, `muted` |
| `prompt` | text in a prompt box |
| `reveal label="..."` | hidden until clicked |
| `stat big=3x tone=...` | a big number and its caption |
| `list big ordered` | YAML list of Markdown strings |
| `cards cols=3`, `grid cols=4`, `flow`, `steps` | YAML list of `{num, icon, label, title, text}` |
| `card` | YAML `{icon, label, title, text, body, tone, hl, plain, reveal}` |
| `kv` | YAML list of `[key, value]` |
| `table` | YAML `{headers: [...], rows: [[...]]}` |
| `bars max=100` | YAML list of `[label, value, shown]` |
| `img src=logo.png height=12` | YAML `{caption}`; the file is `assets/images/logo.png` |
| `splash icon=... word="LEVEL 2!"` | YAML `{caption, chips: [...]}` |
| `nexttoken` | YAML `{prompt, steps}`: next-token probabilities, step by step |
| `cols tpl="1fr 2fr"` | other blocks, columns split by `+++` |
| `quiz time=15 points=1000 id=...` | YAML `{question, options, answer, explain}`: a question of the live quiz (see "The room") |
| `character src=themes/welld/d-hello.svg height=30 place=right` | a mascot that moves (see "Characters"); `place`: inline, left, right, center, corner |
| `raw` | HTML, as is |

Any inline value can be `{raw: "<b>html</b>"}`. Errors say file and line:
`respawn build` checks everything before you present.

## The room

```sh
respawn serve workshop --audience          # http://<your-ip>:8891 on the same network
respawn serve workshop --tunnel            # https://<tunnel.host> from anywhere
respawn serve workshop --tunnel --resume   # restart without losing the room
```

Press `j` for the QR code. Each start gets a new session code; `--resume` keeps the last
one and the room's slide. Polls and questions are kept in `.respawn/` until you clear them.
Only a browser on your own computer drives the room: requests from the network, and
everything that comes through the tunnel, can only read.

### Live quiz

A game show for the room, like the quiz apps of the big conferences. Write the questions
on the slides:

```markdown
::: quiz time=15
question: Which separator splits the columns of a `cols` container?
options: ["`---`", "`+++`", "`:::`", "`|||`"]
answer: B              # a letter, or the number of the option from 1
explain: "`---` starts a new slide and `:::` opens a component."
:::
```

With `--audience` (or `--tunnel`), on the quiz slide:

- **Enter** shows the options and starts the clock. The phones get big answer buttons;
  everyone has the question's seconds, counted from when their phone got the options.
- **Enter** again closes it early (or the time runs out): the right answer lights up, with
  how many picked each option and the three fastest right answers.
- **Enter** once more shows that question's ranking: the points each player made with it,
  the right answers first and the fastest of them on top, then jokers, missed and wrong.
- **k**, at any time (from the question's ranking too), shows the game's leaderboard: the
  total since the last reset, with what the last question added. Both reach the phones,
  where each player sees their own row. **Shift+Enter** plays the question again.

The score holds for the whole game, across every quiz slide of the deck (and across
`respawn serve` restarts: it is kept in `.respawn/`), until "Reset the game" in the
leaderboard.

Players pick a name on their first question. Scoring, set in `respawn.yaml`:

```yaml
quiz:
  time: 15       # seconds per question (a slide can say time=20)
  points: 1000   # a right answer at once; half of it at the last second
  penalty: 250   # lost for a wrong answer
  jokers: 2      # questions each player may skip for free; then a skip costs the penalty
```

The answers never reach the slides' HTML (they are in the speaker notes, `s`), and the
options reach the phones only when the question starts. The game is kept in `.respawn/`
until "Reset the game" on the leaderboard.

One-time tunnel setup (Cloudflare account, a domain on Cloudflare):

```sh
cloudflared tunnel login
cloudflared tunnel create mytalk-live
cloudflared tunnel route dns mytalk-live live.example.dev
```

then `tunnel: {name: mytalk-live, host: live.example.dev}` in `respawn.yaml`.

## A click on the slide

What a click on an empty part of a slide does is `click:` in `respawn.yaml`:

- `shoot`: a shot, with muzzle flash, screen kick, sound and a bullet hole that fades;
- `spinner`: Claude Code's spinner line where you clicked, `✻ Flibbertigibbeting… (2s · ↑ 1.2k
  tokens · esc to interrupt)`, with the glyph turning and the shimmer on the verb. The
  185 verbs come in a shuffled order and do not repeat until all have been shown; Esc
  clears them. Put your own list in `assets/media/spinner-verbs.json`, as `["verb", ...]` or
  `[{"w": "verb", "d": "its definition"}, ...]`: resting the pointer on a line then shows
  the definition and keeps the line until the pointer leaves;
- `coin`: an 8-bit coin jumps out and spins, with a `+100` and a short chiptune. A score in
  the top right corner counts the coins across slides (a click on it resets it), and every
  10th coin is a 1UP with one more heart. At Halloween (`w`) the coins are candies;
- `none`: nothing.

Without `click:`, the theme decides: `borderlands` shoots, `pixel` drops coins, `clean` and
`welld` do nothing (a theme sets `--rsp-click` in its `:root`). `g` in the deck goes
through them, for that browser.

## Characters

A character is an SVG drawing rigged for respawn: every piece that moves is a
`<g data-part="...">` with its pivot, and respawn brings it to life. It breathes, blinks,
twitches its ears, follows the pointer with its eyes and head (or looks around by itself
when nobody moves the mouse), waves now and then, and reacts when clicked or when the
presenter presses `d`: a jump, a cheer, a head shake, or a dance for the puppet.

```markdown
::: character src=themes/welld/d-hello.svg height=30 place=right
:::
```

or on the cover, in `respawn.yaml`: `cover: {character: themes/welld/d-hello.svg}`.

Built in: the WellD mascot "D" in three poses, `themes/welld/d-hello.svg`, `d-peace.svg`
and `d-puppet.svg` (a marionette). Your own: put the SVG under `assets/images/` and name
its parts: `all`, `head`, `body`, `ear-l`/`ear-r`, `eye-l`/`eye-r` (best as black shapes in a
mask over the head, so they can look around and close), `arm-l`/`arm-r`, `leg-l`/`leg-r`;
`data-wave="arm-r"` on the `<svg>` names the arm that waves, and `RSP` in ids is made unique
on each copy. `scripts/rig-welld-mascot.py` shows how the D was rigged from its drawings.
Characters hold still in the PDF and for people who asked their system for less motion.

## Themes

The look of a presentation is set in layers, each one loaded after the previous:

1. **respawn's base style**: layout, components, animations and the default
   `borderlands` look (comic ink, hard shadows, halftone). It comes with the binary, so
   `brew upgrade respawn` improves every presentation.
2. **The theme**, `theme:` in `respawn.yaml`:
   - `borderlands` (default): the comic-book field manual;
   - `clean`: calm slate background, one sans-serif family, straight titles, soft shadows;
   - `welld`: the WellD brand identity (red, violet and teal on the brand's dark background,
     Ubuntu and Noto Serif, the logo on the cover and in the footer, module openers in a
     lit brand gradient). It moves: brand-colour glows drift behind the slides, titles rise
     over a growing gradient line, frosted cards lift in one after the other, the cover's
     swoosh draws itself, and `h` shows D writing code at his laptop. Use `brand: welld.ch`
     for the footer;
   - `pixel`: an 8-bit platformer starring D. A sky in flat bands, pixel clouds, hills and a
     strip of ground under the footer; Press Start 2P and Pixelify Sans; dark dialog boxes
     with a white frame; D on the cover; module openers as "STAGE 03" screens. A click drops
     a coin, `h` has D run in, jump, knock a coin and a heart out of a crate and wave, and
     `w` turns it into night: moon, stars, bats, pumpkins, D in a witch hat. The art comes
     from `scripts/pixel-scene.py`.

   A presentation can have its own: `theme: acme` loads `assets/themes/acme.css`. What `h`
   shows comes from `gif:` in `respawn.yaml`, or else from the theme's
   `images/themes/<theme>/h.svg` (or `.gif`, `.webp`, `.png`), and at Halloween from
   `h-halloween.svg` / `h-christmas.svg` next to it during those editions, when there is one.

   Every built-in theme has its own Halloween edition (`w`): `borderlands` turns pumpkin and
   slime with a moon, bats, a cobweb and a spider; `clean` goes aubergine with a thin crescent
   and two small bats; `welld` keeps the brand at night (violet and pumpkin, a white moon, a
   cobweb, D coding in a witch hat on `h`); `pixel` becomes a night level. A theme styles its
   own under `html.halloween`.

   And a Christmas edition (Shift+W), the same way: `borderlands` gets holly red, pine green
   and gold, a string of comic lights that blink, a tree with its star, a present and falling
   snow; `clean` a pine night with a thin string of small lights, an outlined star and light
   snow; `welld` keeps its red, turns the dark to deep pine, with soft lights in the brand
   colours, a warm star, snow, and D coding in a Santa hat by a small tree on `h`; `pixel` a
   snowy level with pines, D in a Santa hat, presents for coins and a present for the crate.
   Styled under `html.christmas`. `respawn pdf --theme christmas` exports it. Copy
   [`assets/themes/clean.css`](assets/themes/clean.css) to start one; a theme can live in
   its own repository and be copied into each presentation that uses it.
3. **`assets/theme.css`** of the presentation, if it exists: small changes to the theme.

A theme mostly sets the design tokens of `:root`, and overrides a rule only where a token is
not enough:

```css
:root {
    --night: #0f1726;  --panel: #16213a;  --text: #e6ebf5;  --muted: #9aa7bf;
    --yellow: #f5c542; --cyan: #45c6d8;   --magenta: #ef5d8f; /* ...the module accents */
    --ink: #0b1220;                         /* outlines, and text on accent colours */
    --line: calc(var(--u) * .1);            /* outline width (--u = 1% of the slide) */
    --shadow: 0 calc(var(--u) * .4) calc(var(--u) * 1.4) rgba(0, 0, 0, .35);
    --display: 'Ubuntu', sans-serif;        /* titles */
    --body: 'Ubuntu', sans-serif;
    --glow-a: #1d2c4f; --glow-b: #162540;   /* background glows */
    --halftone: transparent;                /* the dot pattern */
    --code-bg: #111a2e; --stripe: #1a2540;  /* code, table rows */
    --mm-node: #2a2630; --mm-text: #fff;    /* Mermaid diagrams: --mm-bg, -border, -line, -font... */
}
```

Fonts and images of a theme go in `assets/fonts/` and `assets/images/`. `respawn build`
checks that the theme exists and lists the ones available. The Halloween (`w`) and Christmas
(Shift+W) editions work over any theme.

Any other built-in file (a script, the notes page) can still be replaced by a file at the
same path in the presentation's `assets/`, for that presentation only.

## Logo

The logo is an extra life: a pixel heart with a play button, and `RESPAWN` with a 1UP
badge. Every version is in [`branding/`](branding/) (full logo, wordmark, icon and app
icon, for dark and light backgrounds and in one colour), with PNG icons and a social preview
in `branding/png/`; [branding/README.md](branding/README.md) says which to use where. The
deck's own favicon (`assets/favicon.ico`) is the heart; a presentation replaces it with an
`assets/favicon.ico` of its own. `scripts/logo.py` builds all of them.

## Development

```sh
go test ./...
go run ./cmd/respawn serve --dir examples/showcase --dev
```

The website is `site/` (plain HTML, CSS and JS, no build step); every push to `main` that
touches it publishes it to GitHub Pages. Open `site/index.html?t=30` to look at the hero
animation at second 30.

Releases: push a `v*` tag. The release workflow builds macOS and Linux binaries, publishes
them, and updates `Formula/respawn.rb`.

## License

Apache 2.0. Contains code from [demoit](https://github.com/dgageot/demoit) by David Gageot
(Apache 2.0); see [NOTICE](NOTICE).
