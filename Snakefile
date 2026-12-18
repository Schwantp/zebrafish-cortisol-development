configfile: "snake_config.yaml"

rule all:
    input:
         expand("00_fastq/snake_qc/{sample}_fastqc.html", sample=config['fastqs'])

rule fastqc:
    input:
        "00_fastq/{sample}.fastq.gz"
    output:
        "00_fastq/snake_qc/{sample}_fastqc.html"
    threads:
        32
    shell:
        'fastqc -t 32 00_fastq/{wildcards.sample}.fastq.gz -o 00_fastq/snake_qc'