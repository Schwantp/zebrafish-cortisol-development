## Experiment

There exist 192 fastq files. These reads originated from 16 different samples: wild-type (AB) or knockout (fmr1) zebrafish embryos at 1, 2, 3, and 5 days post-fertilization, treated with either cortisol or vehicle. The goal of this experiment is to analyze whether cortisol treatment has different effects on development in zebrafish carrying a knockout mutation in a gene linked to Fragile X syndrome in humans.

## Code
Fastqs are stored locally in a folder called `00_fastq`. These are not available on GitHub due to their size. The reads are paired-end.

The full analysis is contained in the jupyter notebook `rna_seq_analysis.ipynb`. Alternatively, the same analysis is stored in the `workflow/` directory as a snakemake pipeline.

`rna_seq_analysis.ipynb` generates the following folders:
* `00_fastq/qc` stores quality control results about the raw fastqs.
* `multiqc/` contains the aggregated analysis of the QC done on the fastq files. There are multiple multiqcs stored in `multiqc/`
* `trimmed/` contains the trimmed fastqs.
* `trimmed/qc` stores quality control results about trimmed fastqs.
* `genome/` contains the zebrafish genome and annotations.
* `genome/star` contains information star generates that are specific to the zebrafish genome but not the fastqs we are using (i.e. the suffix array)
* `star/` contains the star alignments, raw and sorted.
* `alignment/` contains the alignments with duplicates marked and the counted features
* `figures/` contains PCA and volcano plots of our data.

### snakemake
The directory `workflow/` contains a duplicate workflow as is contained in `rna_seq_analysis.ipynb`, with duplicate folders created inside the `workflow/` directory.
* `snake_` is appended to the from of folders containing fastqs to illustrate that the snakemake workflow was tested on a different subset of fastqs than `rna_seq_analysis.ipynb`
* two different config files exist in the `workflow/` directory. Use `snake_config-short.yaml` for the dataset the author used during testing, or `snake_config-long.yaml` for the dataset containing every fastq (with the exception of `1dpf-fmr1-V-3_S1_L001_I1_001.fastq` and `1dpf-fmr1-V-3_S1_L001_I2_001.fastq`, which were excluded from consideration during beta testing in `rna_seq_analysis.ipynb`)
* the snakefile generates duplicates that are rather large. It is best to choose one of `rna_seq_analysis.ipynb` and snakemake to run if hard drive space is a concern, as they lead to the same analysis.
