# Setting up GitHub and Claude Code

This is done once. There are two repositories (GitHub's word for a project folder):

- **fighters-vs-frighters**, private: the whole project. Only you see it.
- **fighters-vs-frighters-play**, public: only the finished game, for the play page. The free GitHub plan shows pages only from public repositories.

## 1. Install

1. GitHub Desktop: https://desktop.github.com. Open it and sign in with your GitHub account.
2. The Claude desktop app: https://claude.com/download. Sign in. You need a paid plan for Claude Code.
3. Only on Windows: Git for Windows, https://git-scm.com/downloads/win. Click Next all the way through, then restart the Claude app.

## 2. Put the project on GitHub

1. Unzip `fighters-vs-frighters-full.zip` to a place where it can stay, for example Documents. You get a folder `fighters-vs-frighters`.
2. GitHub Desktop: File > Add local repository > Choose, and pick that folder (the one with `index.html` in it).
3. It says that this is not a Git repository. Click the link "create a repository" in that message.
4. Change nothing, do not tick the README box, and click Create repository.
5. Click Publish repository at the top. Name: `fighters-vs-frighters`. Leave "Keep this code private" ticked. Click Publish Repository and wait a few minutes.

## 3. Make the play page

1. Go to https://github.com/new. Repository name: `fighters-vs-frighters-play`. Choose Public, switch on the README, and click Create repository.
2. In that repository: Settings > Pages. Source: Deploy from a branch. Branch: main, folder / (root). Click Save.

Use a new repository for this: everything in it is replaced each time.

## 4. Let the first repository fill the second

1. Go to https://github.com/settings/personal-access-tokens/new.
2. Token name: `play page`. Expiration: the longest you are comfortable with. When it runs out, repeat this part.
3. Repository access: Only select repositories, and pick `fighters-vs-frighters-play`.
4. Permissions: add Contents and set it to Read and write.
5. Click Generate token and copy it. GitHub shows it only once. It is like a password: do not send it to anybody, and not to Claude either.
6. Open the private repository `fighters-vs-frighters` on github.com: Settings > Secrets and variables > Actions > New repository secret. Name: `PLAY_TOKEN`. Secret: paste the token. Click Add secret.
7. In the same repository: Actions > Publish the play page > Run workflow > Run workflow. Wait for the green tick.
8. A minute or two later the game is at `https://YOUR-NAME.github.io/fighters-vs-frighters-play/`.

## 5. Open the project in Claude Code

1. Claude desktop app: click Code.
2. Under the text box, choose Local as the place where it runs, then Open folder, and pick the `fighters-vs-frighters` folder.
3. If there is a switch called Worktree, turn it off. Otherwise Claude works on a copy, and you do not see the changes in your folder.
4. First message: `Read CLAUDE.md and tell me in five sentences how we work.`

## Every day

1. Tell Claude in the Code tab what to change. It works in your folder.
2. Double-click `index.html` to try it. Refresh the browser after each change.
3. When you like it: GitHub Desktop. If changes are listed on the left, write a few words under them and click Commit to main. Then click Push origin at the top.
4. A few minutes later the play page has the new version.

If something went wrong: GitHub Desktop > History > right-click the change > Revert changes in commit.

## Notes while you play

1. Open the play page. Options > Cheat code: DEV.
2. Press F2 when something is wrong, write what it is, and click Save note.
3. When you are done: F2 > Download notes. Move the file into the project folder and tell Claude: `Work through my notes.`

On the play page each note gets a picture. If you open the game by double-click, the browser does not allow the picture. Everything else is kept.

## New pictures and animations

These need tools that are hard to install on Windows. Start such a session with Cloud instead of Local and pick the repository `fighters-vs-frighters`. Cloud works on its own copy on GitHub: when it is done, let it create a pull request, merge it on github.com, and click Fetch origin, then Pull origin, in GitHub Desktop.
