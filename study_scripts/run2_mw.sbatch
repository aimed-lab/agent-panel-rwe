#!/bin/bash
#SBATCH --job-name=panel-run
#SBATCH --partition=express
#SBATCH --time=02:00:00
#SBATCH --mem=64G
#SBATCH --cpus-per-task=16
#SBATCH --output=/scratch/user/panel/logs/run-%j.log
T=/scratch/user/panel
hostname; date
bash $T/${ENTER:-enter.sh} env MAXC="${MAXC:-2}" EXECUTOR="$EXECUTOR" ARM="${ARM:-D}" D_TARGET="$D_TARGET" D_ROUNDS="$D_ROUNDS" START="$START" PEERS="$PEERS" bash $T/run_inside2_mw.sh "$@"
