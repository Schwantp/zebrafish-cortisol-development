configfile: "snake_config.yaml"

rule all:
    input:
        expand('snake_trimmed/{fastq}_R1_001.fastq.gz', fastq=config['fastqs']),
        expand("00_fastq/snake_qc/{fastq}_R1_001_fastqc.html", fastq=config['fastqs']) + expand("00_fastq/snake_qc/{fastq}_R2_001_fastqc.html", fastq=config['fastqs'])
        # # expand is a python function and you can add lists with +  in python


rule fastqc:
    input:
        "00_fastq/{sample}.fastq.gz"
    output:
        "00_fastq/snake_qc/{sample}_fastqc.html"
    # threads:
    #     32
    shell:
        'fastqc -t 32 {input} -o 00_fastq/snake_qc'

rule trim:
    input:
        # "00_fastq/{sample}.fastq.gz"
        R1="00_fastq/{sample}_R1_001.fastq.gz",
        R2="00_fastq/{sample}_R2_001.fastq.gz"
    output:
        'snake_trimmed/{sample}_R1_001.fastq.gz',
        'snake_trimmed/{sample}_R2_001.fastq.gz'
    shell:
        'cutadapt -a AGATCGGAAGAGCACACGTCTGAACTCCAGTCA -A AGATCGGAAGAGCGTCGTGTAGGGAAAGAGTGT -j 32 -q 20 -Q 20 -m 20 \
            -o ./trimmed/{wildcards.sample}_R1_001.fastq.gz \
            -p ./trimmed/{wildcards.sample}_R2_001.fastq.gz \
            {input.R1} {input.R2}; '


# !for fastq in 00_fastq/*_R1_001.fastq.gz; do \
#     sample_name=$(basename "$fastq" _R1_001.fastq.gz); \
#     echo "Trimming $sample_name"; \
#     cutadapt -a AGATCGGAAGAGCACACGTCTGAACTCCAGTCA -A AGATCGGAAGAGCGTCGTGTAGGGAAAGAGTGT -j 32 -q 20 -Q 20 -m 20 \
#         -o ./trimmed/${sample_name}_R1_001.fastq.gz \
#         -p ./trimmed/${sample_name}_R2_001.fastq.gz \
#         00_fastq/${sample_name}_R1_001.fastq.gz 00_fastq/${sample_name}_R2_001.fastq.gz; \
# done
