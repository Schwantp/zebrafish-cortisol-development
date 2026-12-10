#!/bin/bash

# ---- SLURM SETTINGS ---- #

# -- Job Specific -- #
#SBATCH --job-name="alignment_qc"	# What is your job called?
#SBATCH --output=%j-alignment_qc-out.txt	# Output file - Use %j to inject job id, like output-%j.txt
#SBATCH --error=%j-alignment_qc-err.txt	# Error file - Use %j to inject job id, like error-%j.txt

#SBATCH --partition=week	# Which group of nodes do you want to use? Use "GPU" for graphics card support
#SBATCH --time=7-00:00:00	# What is the max time you expect the job to finish by? DD-HH:MM:SS
##SBATCH --account=2271.biol.343.001

# -- Resource Requirements -- #
#SBATCH --mem=64G		# How much memory do you need?
#SBATCH --ntasks-per-node=32	# How many CPU cores do you want to use per node (max 64)?
#SBATCH --nodes=1		# How many nodes do you need to use at once?
##SBATCH --gpus=0		# Do you require a graphics card? How many (up to 3 per node)? Remove the first "#" to activate.

# -- Email Support -- #
#SBATCH --mail-type=ALL		# What notifications should be emailed about? (Options: NONE, ALL, BEGIN, END, FAIL, QUEUE) 

# ---- YOUR SCRIPT ---- #
module load python-libs
source activate zebrafish-rna-seq
samtools flagstat star/Aligned.out.bam
samtools sort -@ 32 -o star/Aligned_sorted.out.bam star/Aligned.out.bam
# qualimap bamqc -nt 32 --java-mem-size=64G -outdir star/bam -bam star/Aligned_sorted.out.bam  --feature-file genome/annotations.gtf
# /var/log/slurm/job444483/slurm_script: line 26: qualimap: command not found
# error while running as a script
# so comment out command and rerun in jupyter notebook