# Energy Game - Tech Externship Team 3

A turn-based energy management game by Syd, Charles, and Victoria, with mentor Jonathan.

## First milestone

Work together on the basic structure: display money, make one button change it, and define an end condition. Start with the smallest working steps and commit each one. Pygame-ce with pygame_gui is the proposed visual stack; confirm it with the team and mentor.

## Getting started

Accept the collaborator invitation, then use Git: Clone in VS Code with:

https://github.com/sydsu2/energy-game.git

Use Python 3.13 if possible. The initial console prototype requires no external packages.

macOS terminal:
```sh
python3.13 -m venv .venv
source .venv/bin/activate
python main.py
```

Windows PowerShell (no activation needed):
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe main.py
```

## Daily collaboration

- Start with a clean working tree and pull the latest updates.
- Agree on shared data and function names before splitting work.
- Make a small change, save, run, and review the diff.
- Stage the intended files, commit with a clear message, then push.
- Ask a teammate to pull and verify the result. Resolve conflicts together; do not force-push shared history.
- Use branches and pull requests for larger changes.
- Never commit .venv, passwords, access tokens, or private configuration.

## Learning links

- [GitHub basics](https://docs.github.com/en/get-started/start-your-journey/hello-world)
- [pygame-ce](https://pyga.me/docs/)
- [pygame_gui](https://pygame-gui.readthedocs.io/en/latest/quick_start.html)
