#!/bin/bash

# ---- SLURM SETTINGS ---- #

# -- Job Specific -- #
#SBATCH --job-name="star_alignment"	# What is your job called?
#SBATCH --output=%j-star_alignment-out.txt	# Output file - Use %j to inject job id, like output-%j.txt
#SBATCH --error=%j-star_alignment-err.txt	# Error file - Use %j to inject job id, like error-%j.txt

#SBATCH --partition=week	# Which group of nodes do you want to use? Use "GPU" for graphics card support
#SBATCH --time=7-00:00:00	# What is the max time you expect the job to finish by? DD-HH:MM:SS
#SBATCH --account=2271.biol.343.001

# -- Resource Requirements -- #
#SBATCH --mem=128G		# How much memory do you need?
#SBATCH --ntasks-per-node=32	# How many CPU cores do you want to use per node (max 64)?
#SBATCH --nodes=1		# How many nodes do you need to use at once?
##SBATCH --gpus=0		# Do you require a graphics card? How many (up to 3 per node)? Remove the first "#" to activate.

# -- Email Support -- #
#SBATCH --mail-type=ALL		# What notifications should be emailed about? (Options: NONE, ALL, BEGIN, END, FAIL, QUEUE) 

# ---- YOUR SCRIPT ---- #
# My first job failed sometime between finishing the first and second passes with exit code 1, so I need to rerun the second pass
module load python-libs
source activate zebrafish-rna-seq
STAR \
--runThreadN 32 \
--runMode alignReads \
--genomeDir genome/star \
--readFilesManifest manifest.tsv \
--readFilesCommand zcat \
--outSAMtype BAM Unsorted \
--outSAMunmapped Within \
--outSAMattributes NH HI AS nM RG \
--outFileNamePrefix star/ \
--limitSjdbInsertNsj 2535431 \
--sjdbFileChrStartEnd star/SJ.out.tab
mv star/Log.final.out star/second-pass.final.out