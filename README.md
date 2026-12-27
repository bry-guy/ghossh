# ghossh

**ssh, with typing that feels local.**

Over ssh, every key goes to the server and back before you see it. From Seattle to
Virginia that is 64 ms a key, and on a bad connection several times more. At a shell
prompt you get used to it. Writing paragraphs to a coding agent on a remote machine,
you don't.

[mosh](https://mosh.org) showed that a terminal can draw the key first and check
later. But it has to guess what the key will do, from what is on the screen. The
program doesn't have to guess. It knows where its text field is and what typing does
there. What's missing is a common way to say so.

**[Local Echo Hints](spec/local-echo-hints.md)** is a proposal for that. With each frame
the program sends a short escape sequence (OSC 7600): the cursor is in a text field,
with this much text around it and this much room. The terminal draws your keys at
once, and the program's next frame replaces them.

ghossh is the proposal at work, and an ssh you can use today. It runs over your own
`ssh`, keeps sessions through dropped connections, and is built on libghostty.

    mise use -g github:bry-guy/ghossh

    ghossh host                            same options and config as ssh
    ghossh host claude
    ghossh --resume host                   back to a session that is still running

To feel the difference on a fast network, slow it down by 100 ms each way with
[delay](https://github.com/rom1v/delay) (`apt install delay`, or `make` it):

    ssh    -o ProxyCommand='delay 100 | nc %h %p | delay 100' host
    ghossh -o ProxyCommand='delay 100 | nc %h %p | delay 100' host

## Does it work?

Typed keys on screen within 16 ms, one frame, on a simulated 150 ms link:

| | ssh | mosh | ghossh, guessing | ghossh, with hints |
|---|---:|---:|---:|---:|
| Neovim | 0% | 90% | 87% | **100%** |
| Emacs | 0% | 90% | 94% | **100%** |
| pi | 0% | 91% | 94% | **100%** |
| bash | 0% | 92% | 100%* | |
| Claude Code | 0% | 90% | 100%* | |
| Codex | 0% | 90% | 100%* | |

Guessing misses the first keys at each new prompt: ghossh has to see a few come back
before it trusts the place. *It gets every key in the last three only because it has
been taught their prompts. A program that sends hints needs no teaching, and nobody
has to guess what its keys do.

**Hints need nothing on the server.** ghossh guesses with a helper beside the program,
but hints come from the program itself, so any terminal could use them over plain ssh.
With that helper's knowledge switched off, Neovim, Emacs and pi still got 100%, also at
400 ms with 5% packet loss.

Only the drawing is instant. Enter, menus and output take as long as they do over ssh:
ghossh hides the round trip and can't shorten it. More programs and links, a real
network, the method and its limits: [demo](demo/README.md).

## When it's wrong

The program always gets exactly the keys you typed. A wrong character is only on your
screen, for about a round trip, until the program's own output replaces it. Passwords
and other hidden input are not drawn. `Guess no` in `~/.ghossh` leaves only what
programs say themselves; `--no-predict` turns off both.

## What else is different from ssh

ghossh runs your own `ssh`, so keys, config, agents, jump hosts and port forwarding
work, with no open port and no setup. The first time, it copies itself to
`~/.cache/ghossh` on the host.

- Lose the network, change it, or sleep: keep typing, it reconnects.
- Your terminal gets the program's own output, so scrollback, images and links work.
- Closing the window ends the session, as with ssh, unless you say otherwise.
- Remote clipboard and `xdg-open` reach your machine if
  [orangeade](https://github.com/bry-guy/orangeade) is on the host.
- Pipes, scripts, `-N`, `-W`, and hosts that can't run ghossh go to plain ssh.
  `scp`, `rsync` and `git` keep using ssh themselves.

`~/.ghossh` is written like `~/.ssh/config`; the first match counts for each setting:

    Host devbox *.agents
      OnWindowClose keep
    Host prod
      Guess no

`ghossh --resume host` brings a kept session back. A kept shell with nothing running
in it is ended after a week.

## Add hints to a program

For a one-line text field, this after each frame is most of it. Here there are 5
cells of text before the cursor, none after it, and 60 to the edge:

    \e]7600;b=5:a=0:w=60\e\\

The [spec's appendix](spec/local-echo-hints.md#appendix-a-minimal-sender) has the rest,
and there is code for [Neovim](sdk/nvim), [Emacs](sdk/emacs), [pi](sdk/pi),
[JavaScript](sdk/js) and [Go](leh). To compare your program's hints with what it draws:

    mise run build && bin/leh yourprogram

## Status

New. The protocol is a draft, and ghossh is the only terminal software that supports it
so far. Tests run on Linux and macOS, but it has had little daily use.

Most of the code and text here was written by AI agents, directed by
[Bryan Smith](https://github.com/bry-guy). The tests and benchmarks are in the
repository, so you can check the claims yourself.

Without mise, unpack a [release](https://github.com/bry-guy/ghossh/releases) into a
directory on your `PATH`. Keep its files together: `ghossh` is for your system, the
others are what it copies to hosts. To build them:
`mise install && mise x -- scripts/release.sh`.

MIT licensed.
