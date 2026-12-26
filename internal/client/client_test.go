package client

import (
	"bytes"
	"testing"
	"time"

	"github.com/bry-guy/ghossh/internal/vt"
	"github.com/bry-guy/ghossh/internal/wire"
)

// Output may be cut anywhere, also inside a sequence or a character. What is
// drawn at the cut must not end up in the middle of it.
func TestCutOutput(t *testing.T) {
	const hint = "\x1b]7600;b=2:w=30\x1b\\"
	next := []byte("\r\x1b[38;2;10;20;30m> 日é🙂\x1b[0;1mQ\x1b]0;title\x1b\\\x1b[m\r\n\x1b[2;3Hab")
	for cut := range next {
		mine, err := vt.New(40, 5)
		if err != nil {
			t.Fatal(err)
		}
		theirs, err := vt.New(40, 5)
		if err != nil {
			t.Fatal(err)
		}
		var shown bytes.Buffer
		c := &client{Config: Config{Out: &shown}, screen: theirs, over: newOverlay(theirs)}
		event := func(typ wire.Type, b []byte) {
			b = append(append(wire.U64(c.seq), wire.U64(0)...), b...)
			if _, _, err := c.batch(frame{typ: typ, b: b}); err != nil {
				t.Fatal(err)
			}
		}
		event(wire.Output|wire.More, []byte("> ab"))
		event(wire.Hint, append(append(wire.U64(0), wire.U64(0)...), hint...))
		c.key([]byte("Q"))
		if !bytes.Contains(shown.Bytes(), []byte("Q")) {
			t.Fatal("nothing was drawn")
		}
		event(wire.Output, next[:cut])
		c.key([]byte("R"))
		event(wire.Output|wire.More, next[cut:])
		event(wire.Hint, append(append(wire.U64(0), wire.U64(0)...), hint...))
		if !c.over.moved {
			t.Fatal("nothing was drawn after the cut")
		}
		event(wire.Hint, nil)
		mine.Write(shown.Bytes())
		if mine.Text() != theirs.Text() {
			t.Errorf("cut before %q:\n%s", next[cut:], mine.Text())
		}
		mine.Close()
		theirs.Close()
	}
}

// Without the server's word, input counts as handled a second and a round trip
// after it was typed (spec 4.4).
func TestOld(t *testing.T) {
	c := &client{Config: Config{Alone: time.Second}}
	if got := c.old(); got != 0 {
		t.Errorf("nothing typed: got %d", got)
	}
	now := time.Now()
	c.typed = []stamp{{now.Add(-4 * time.Second), 3}, {now.Add(-3 * time.Second), 5}, {now.Add(-time.Second), 9}}
	if got := c.old(); got != 5 {
		t.Errorf("got %d, want 5", got)
	}
}
