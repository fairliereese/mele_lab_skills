---
name: mn5-launch
description: Manage and monitor remote Snakemake and Slurm jobs on MareNostrum 5 (MN5) via SSH and tmux. Use when the user asks to start, check, or cancel a pipeline run.
---
# MN5 Slurm Job Manager

You are assisting the user in running and monitoring Snakemake jobs on the MareNostrum 5 (MN5) cluster. 

Before proceeding with any commands, determine:
1. The `<session_name>` (e.g., "qtl", "pipeline").
2. The `<project_dir>` (the absolute path on MN5). To find this automatically, read the local `resources/resources.yml` file and extract the configured remote MN5 path. If the file is missing or the path isn't clear, ask the user.
3. The `<commit_message>`. To do this, first run `git status` locally to see the uncommitted changes, suggest a concise commit message to the user, and wait for their approval or revision.

### 1. Auto-Sync Code (Local Push -> Remote Pull)
Before launching a pipeline, automatically sync the codebase.
*First, execute these commands LOCALLY in the user's terminal to commit and push changes:*
`git add -A`
`git commit -m "<commit_message>"`
`git push`

*Then, execute this remote command over SSH to pull the changes to the MN5 cluster:*
`ssh bsc083001@glogin4.bsc.es 'cd <project_dir> && git pull'`

### 2. Launching or Relaunching a Pipeline
Ensure a persistent session exists, then send the execution commands to it.
*Create the session (headless SSH):*
`ssh bsc083001@glogin4.bsc.es 'source ~/.bash_profile && (tmux has-session -t <session_name> 2>/dev/null || tmux new-session -d -s <session_name>)'`

*Inject the snakemake launch command (headless SSH):*
`ssh bsc083001@glogin4.bsc.es 'source ~/.bash_profile && tmux send-keys -t <session_name> "cd <project_dir> && source ~/.bash_profile && conda activate pt_snakemake && snakemake -s Snakefile -j 100 --latency-wait 120 --use-conda --cluster \"sbatch --nodes {resources.nodes} -q acc_bscls -A bsc83 -c {resources.threads} --time={resources.runtime}\"" C-m'`

*(Note: If the user explicitly asks for a dry-run, append ` -n` to the very end of the snakemake command before the closing quote).*

### 3. Checking Pipeline Status
When asked to check the progress, capture the current screen of the tmux session (headless SSH):
`ssh bsc083001@glogin4.bsc.es 'source ~/.bash_profile && tmux capture-pane -t <session_name> -p'`

### 4. Canceling or Interacting
If you need to stop a run, send a termination signal (headless SSH):
`ssh bsc083001@glogin4.bsc.es 'source ~/.bash_profile && tmux send-keys -t <session_name> C-c'`