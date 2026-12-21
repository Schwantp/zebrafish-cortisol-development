import pandas as pd
import numpy as np
from sklearn.metrics import pairwise_distances
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from pydeseq2.dds import DeseqDataSet
from pydeseq2.default_inference import DefaultInference
from pydeseq2.ds import DeseqStats  



# counts_df = pd.read_csv('alignment/star_counts.tsv', sep='\t', header=1)
counts_df = pd.read_csv('workflow/alignment/star_counts.tsv', sep='\t', header=1)

star_cols = [c for c in counts_df.columns if "dpf" in c]
# removes 5 columns: 
ct_df = counts_df[['Geneid']+ star_cols].copy()
print(f'after making counts_df smaller\n{ct_df=}')

prefix = "alignment/star.bam:"
def strip_prefix(name: str) -> str:
    return name.replace(prefix, "")
ct_df.rename(columns={c: strip_prefix(c) for c in star_cols}, inplace=True)
print(f'after renaming columns\n{ct_df=}')

#Filter such that remove any gene with sum of counts <= 10
initial = ct_df.shape[0]
sample_cols = [c for c in ct_df.columns if c != "Geneid"]
sample_cols

ct_df['total_counts'] = ct_df[sample_cols].sum(axis=1)
ct_df = ct_df[ct_df['total_counts'] >= 10]
final = ct_df.shape[0]
print(f'removed {initial - final} rows')
print(f'after removing any gene with sum of counts <=10\n{ct_df=}')


initial = ct_df.shape[0]
# filter to remove any gene with nonzero value in <= 6 columns

# ct_df[sample_cols]
ct_df['nonzero_samples'] = ct_df[sample_cols].astype(bool).sum(axis=1)

ct_df = ct_df[ct_df['nonzero_samples'] > 6]
final = ct_df.shape[0]
print(f'removed {initial - final} rows')
print(f'after removing gene with values in fewer than 6 columns\n{ct_df=}')

## Sample QC with clustering and PCA
# get the names of the columns that have the counts
# sample_cols 

# turn this into a matrix
counts_m = ct_df[sample_cols].copy()

# # make the index of counts_m the Geneid column from the counts_filt
counts_m.index = ct_df["Geneid"].values
print(f'the counts matrix is\n{counts_m}')

# transpose the matrix
X = counts_m.to_numpy().T  

# # get a list of the sample names
# sample_names = counts_m.columns.tolist()
sample_cols

# # calculate the distance between samples
D = pairwise_distances(X, metric="euclidean")

# # convert those distances to a data framee
dists_df = pd.DataFrame(D, index=sample_cols, columns=sample_cols)

dists_df.round(0)

# unscaled
# Data don't fit linear assumptions
fig = sns.clustermap(
    dists_df,
    cmap="viridis",
    method="average",
    z_score=None,
    standard_scale=None,
    figsize=(8, 8)
)
fig.savefig('workflow/snake_final/snake_figures/cluster_map.png')
print('saved figure cluster map')


# log transform and transpose to samples x genes again
X = np.log10(counts_m.to_numpy() + 1.0).T 
sample_names = counts_m.columns.tolist()

# scale features (genes) across samples
scaler = StandardScaler(with_mean=True, with_std=True)
X_scaled = scaler.fit_transform(X)
print(f'after scaling features across samples\n{X_scaled=}')

sample_ids = list(counts_m.columns)
# sample_ids
# create a DataFrame with sample_id
metadata = pd.DataFrame({"sample_id": sample_ids})
# metadata
parts = metadata["sample_id"].str.split("-", expand=True)
# parts = metadata["sample_id"].str.extract(
#     r"^(?P<treatment>[^-]+)-(?P<bio_rep>\d+)(?P<tech_rep>[a-z]+)$"
# )
parts['age (dpf)'] = parts[0].str[0]
parts = parts.drop(columns=0)
# parts[1].unique() #array(['AB', 'fmr1'], dtype=object) # wild type or knockout
# parts[2].unique() #array(['C', 'V'], dtype=object) # cortisol or vehicle
# parts[3] # bio rep?
parts.rename({1:'genotype', 2:'chemical', 3:'bio_rep'},axis=1, inplace=True)
parts['treatment'] = parts['genotype'] +'_'+ parts['chemical']
# parts = parts.drop(columns=['genotype', 'chemical'])
# parts
metadata = pd.concat([metadata, parts], axis=1)
metadata = metadata.set_index("sample_id")
print(f'{metadata=}')

# metadata.to_csv('snake_final/view_metadata.csv')

n_components = min(X_scaled.shape)
pca = PCA(n_components=n_components, random_state=0)  
scores = pca.fit_transform(X_scaled)        
# explained = pca.explained_variance_ratio_

scores_df = pd.DataFrame(
    scores[:, :2],  # PC1 and PC2 for plotting
    index=sample_names,
    columns=["PC1", "PC2"]
)

plot_df = scores_df.join(metadata[["treatment", "bio_rep", 'age (dpf)']], how="left")

# plot
fig, ax = plt.subplots()

# plt.figure(figsize=(7, 6))
sns.scatterplot(
    data=plot_df,
    x="PC1",
    y="PC2",
    hue="treatment",     # color by treatment
    # hue='genotype',
    # size='genotype',
    style="age (dpf)",     
    # style='bio_rep',
    s=80
)
plt.title("PCA: PC1 vs PC2")
plt.legend(bbox_to_anchor=(1.05, 1), loc="upper left", borderaxespad=0.)
plt.tight_layout()
plt.show()
fig.savefig('workflow/snake_final/snake_figures/PCA_scaled_untransformed.png')

# biological replicate ID for each library, e.g. DMSO_1, cortisol_3 in our original experiment
# # bio_id = metadata["treatment"].astype(str) + "_" + metadata["bio_rep"].astype(str)
# sample_cols

# sum raw counts across technical replicates (genes x biological replicates)
counts_bio = counts_m.T.groupby(sample_cols).sum().T.astype(int)

# one metadata row per biological replicate
metadata_bio = metadata.groupby(sample_cols)[["genotype","chemical", "bio_rep"]].first()
# metadata_bio["n_tech_reps"] = metadata.groupby(sample_cols).size()
metadata_bio.index.name = "sample_id"

print(f'{metadata_bio.iloc[10:30]=}')

inference = DefaultInference(n_cpus=32)

#DeseqDataSet is a very important function which defines our experiment
# factor is the thing we want to compare
dds = DeseqDataSet(
    counts=counts_bio.T,         # samples x genes, integer counts
    metadata=metadata_bio,       # DataFrame indexed by sample_id
    design_factors=['genotype', 'chemical'],
    refit_cooks=True,
    inference=inference
)

dds

# Fit the model
dds.deseq2()
dds

print('View gene-level log-fold changes')
print(f'{dds.varm["LFC"]=}')

# view stats tests
stat_res = DeseqStats(dds, inference=inference)
print(f'{stat_res.summary()=}')

# Vehicle vs Cortisol compares well to original paper, so continue to answer questions about it.

# view a specific gene: irg1l has been featured in previous research.

summary = stat_res.results_df
summary['gene_id'] = summary.index
summary = summary.reset_index()
print('view a specific gene: irg1l has been featured in previous research.')
print(summary.loc[summary['gene_id'] == 'irg1l'])

# view a volcano plot
x = summary['log2FoldChange'].to_numpy()
y = -np.log10(summary['padj'].to_numpy())

sig = (summary['padj'] < 0.05) & (summary['log2FoldChange'].abs() >= 1)

fig, ax = plt.subplots()
plt.axhline(-np.log10(0.05), color='red', linestyle='--', linewidth=1)
plt.axvline(1, color='gray', linestyle='--', linewidth=1)
plt.axvline(-1, color='gray', linestyle='--', linewidth=1)
plt.scatter(x[~sig], y[~sig], s=3, color='steelblue', alpha=0.7, label='NS')
plt.scatter(x[sig], y[sig], s=6, color='tomato', alpha=0.8, label='DE\n(padj<0.05 & |LFC|≥2)')
plt.legend(loc='upper right', bbox_to_anchor = (1,-.1))
plt.xlabel('log2FoldChange'); plt.ylabel('-log10(padj)')
plt.title('Volcano plot for Cortisol vs Vehicle'); plt.tight_layout(); plt.show()
fig.savefig('workflow/snake_final/snake_figures/volcano_plot_cortisol_vs_vehicle')
print('saved volcano plot to file')

# Save DEGs to file

degs = (summary.loc[sig, ['gene_id', 'log2FoldChange', 'padj']].sort_values('padj'))

degs.to_csv('workflow/snake_final/DEGs_cortisol_vs_vehicle.csv', index=False)
print('saved DEGs to file')

# add variance stabilizing transformation to dds object
dds.vst()

# dds.layers['vst_counts']
print(f'{dds.obs=}')

X = dds.layers["vst_counts"]   # shape: (samples, genes)
obs = dds.obs  # sample metadata DataFrame

#same number of components as above
pca = PCA(n_components=n_components, random_state=0)

scores = pca.fit_transform(X)        
# explained = pca.explained_variance_ratio_

scores_df = pd.DataFrame(
    scores[:, :2],  # PC1 and PC2 for plotting
    index=dds.obs_names,
    columns=["PC1", "PC2"]
)

plot_df = scores_df.join(metadata_bio[["chemical", 'genotype', "bio_rep"]], how="left")

# plot
fig, ax = plt.subplots()
sns.scatterplot(
    data=plot_df,
    x="PC1",
    y="PC2",
    hue="genotype",
    # hue='chemical',     
    style="bio_rep", 
    s=80
)
plt.title("PCA: PC1 vs PC2")
plt.legend(bbox_to_anchor=(1.05, 1), loc="upper left", borderaxespad=0.)
plt.tight_layout()
plt.show()
fig.savefig('workflow/snake_final/snake_figures/PCA_transformed')
print('saved transformed PCA to file')
# clusters are clear for genotype but not for chemical treatment, suggesting genotype had a stronger effect on gene expression. 