## Experiment

There exist 192 fastq files. These reads originated from 16 different samples: wild-type (AB) or knockout (fmr1) zebrafish embryos at 1, 2, 3, and 5 days post-fertilization, treated with either cortisol or vehicle. The goal of this experiment is to analyze whether cortisol treatment has different effects on development in zebrafish carrying a knockout mutation in a gene linked to Fragile X syndrome in humans.

## Code
Fastqs are stored locally in a folder called `00_fastq`. These are not available on GitHub due to their size. The reads are paired-end.

`multiqc/` contains the aggregated analysis of the QC done on the fastq files.

The full analysis is contained in the jupyter notebook `rna_seq_analysis.ipynb`.