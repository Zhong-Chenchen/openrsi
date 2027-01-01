# Input data

`agn_table.csv` is generated from the 41-row Table I in the opened `2412.19665` TeX source, with explicit LF line termination (`lineterminator='\n'`). Fluxes are log10 cgs fluxes; luminosity columns ending in `_printed` are retained only for an audit against the paper. The analysis reconstructs luminosities from flux and redshift, as the paper does. Lag columns are rest-frame days and their upper/lower errors are positive magnitudes.

`sigma_proxy.csv` contains the 28-object match described in [source_audit.md](../source_audit.md), with velocity dispersions and errors in km/s. The priority is galaxy-aperture IFU, additional Table 6 literature values, then the positive stellar SIGMA entries in the SDSS-RM catalogue. The column aperture_note includes the seven SDSS identifiers and warning flags. Each object appears at most once.

`src/prepare_figure.py` requires the arXiv:2412.19665 source archive, SHA-256 bbe9384b8e5faf23bc965a3f0771a36f03ae34f0f5d38bbcd016a16efc1839ac, for cosmo.tex and Fig/edd.pdf. The marker extraction reads the latter under data/raw. The optional archive and FITS paths support offline use.

`source_manifest.csv` lists each public URL, the expected archive or PDF SHA256 from the acquisition log, and its role. The optional historical source downloader records acquisitions for the original literature audit. The current commands are in ../README.md.
