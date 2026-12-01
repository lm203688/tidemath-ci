"""CI-only patcher for TideMath: injects a slow hands-free tour for App Store screenshots.

Runs inside the GitHub Actions workspace only; the repo source is untouched.
"""

import pathlib
import sys

TOUR = """
  // CI screenshot tour: sweeps the page slowly, then opens the station and settings sheets.
  useEffect(() => {
    let alive = true;
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    const scroll = (y) => {
      if (scrollRef.current) scrollRef.current.scrollTo({ y, animated: false });
    };
    (async () => {
      await wait(2500);
      if (!alive) return;
      update({ units: 'ft', use24: true, datum: 'MLLW' });
      await wait(1500);
      for (let i = 0; i <= 9; i += 1) {
        if (!alive) return;
        scroll(i * 180);
        await wait(7000);
      }
      if (!alive) return;
      scroll(0);
      await wait(3000);
      if (!alive) return;
      setPickerOpen(true);
      await wait(3000);
      setQuery('Boston');
      await wait(9000);
      if (!alive) return;
      setPickerOpen(false);
      await wait(3000);
      setSettingsOpen(true);
      await wait(20000);
    })();
    return () => {
      alive = false;
    };
  }, [update]);
"""


def patch():
    app = pathlib.Path("App.js")
    s = app.read_text()

    if "useRef" not in s.split("\n")[0]:
        s = s.replace(
            "import React, { useCallback, useEffect, useMemo, useState } from 'react';",
            "import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';",
            1,
        )

    if "scrollRef" not in s:
        anchor = "  const [query, setQuery] = useState('');"
        if anchor not in s:
            sys.exit("anchor missing: query state")
        s = s.replace(anchor, anchor + "\n  const scrollRef = useRef(null);", 1)
        if "<ScrollView ref={scrollRef}" not in s:
            s = s.replace("<ScrollView\n", "<ScrollView\n        ref={scrollRef}\n", 1)

    if "CI screenshot tour" in s:
        print("App.js already patched")
    else:
        anchor = "  const nowCard = ("
        if anchor not in s:
            sys.exit("anchor missing: nowCard")
        s = s.replace(anchor, TOUR + "\n" + anchor, 1)
        print("App.js patched")

    app.write_text(s)


if __name__ == "__main__":
    patch()
