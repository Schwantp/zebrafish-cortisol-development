configfile: "snake_config.yaml"

rule all:
    input:
        expand('snake_trimmed/snake_qc/{fastq}_R1_001_fastqc.html', fastq=config['fastqs']) + expand('snake_trimmed/snake_qc/{fastq}_R2_001_fastqc.html', fastq=config['fastqs']),
        expand('snake_trimmed/{fastq}_R1_001.fastq.gz', fastq=config['fastqs']),
        expand("00_fastq/snake_qc/{fastq}_R1_001_fastqc.html", fastq=config['fastqs']) + expand("00_fastq/snake_qc/{fastq}_R2_001_fastqc.html", fastq=config['fastqs'])
        # # expand is a python function and you can add lists with +  in python

# notice that sample here isn't the same as sample in rule trim
# This makes sense because we need to trim every fastq individually, but when we trim we want to keep paired ends in mind.
# {sample} isn't specified elsewhere in the code
# instead it's inferred by what we need to make the requested files in rule all, so it's reasonable that we would have two different samples
rule fastqc:
    input:
        "00_fastq/{sample_long}.fastq.gz"
    output:
        "00_fastq/snake_qc/{sample_long}_fastqc.html"
    threads:
        32
    shell:
        'fastqc -t {threads} {input} -o 00_fastq/snake_qc'

rule trim:
    input:
        # "00_fastq/{sample}.fastq.gz"
        R1="00_fastq/{sample}_R1_001.fastq.gz",
        R2="00_fastq/{sample}_R2_001.fastq.gz"
    output:
        oR1='snake_trimmed/{sample}_R1_001.fastq.gz',
        oR2='snake_trimmed/{sample}_R2_001.fastq.gz'
    shell:
        'cutadapt -a AGATCGGAAGAGCACACGTCTGAACTCCAGTCA -A AGATCGGAAGAGCGTCGTGTAGGGAAAGAGTGT -j 32 -q 20 -Q 20 -m 20 \
            -o {output.oR1} \
            -p {output.oR2} \
            {input.R1} {input.R2}; '

rule trim_qc:
    input:
        'snake_trimmed/{sample_long}.fastq.gz'
    output:
        'snake_trimmed/snake_qc/{sample_long}_fastqc.html'
    threads:
        32
    shell:
        'fastqc -t {threads} {input} -o snake_trimmed/snake_qc'

