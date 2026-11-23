# repo/

Mount point for the repositories this workspace integrates, as **git submodules**.

Add one with Claude:

```
/clone-repo git@github.com:org/project.git [name] [branch]
```

or manually (then run `/refresh-repo-memory <name>` to generate memory):

```bash
git submodule add -b main --name <name> -- <url> repo/<name>
```

After cloning this workspace elsewhere: `git submodule update --init --recursive`
(or `scripts/bootstrap.sh`).

Each repo keeps its own history, branches and remotes. Commit inside `repo/<name>` on a
feature branch; bumping the pointer here is a separate workspace commit.
Agent memory for each repo lives outside it, in `memory/repos/<name>/`.
