# Estimating forest biomass with LiDAR plots

How well does a canopy model transfer to a different survey block? This example follows my work on the Carbon Map and Model project. It holds out entire blocks so neighboring plots in one block stay together.

Across four held-out survey blocks, mean absolute error is 6.68 Mg/ha on the synthetic plots.

## Run the example

Use Python 3.11 or 3.12 in a virtual environment. Run these commands from the repository root.

```sh
python -m pip install -r requirements.txt
python biomass.py
python biomass.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](biomass.py) · [Tests](test_biomass.py)

## How it works

Join canopy height at the 95th percentile and canopy cover fraction to field plot biomass density. Fit a linear model in log space. Each validation fold trains on three survey blocks and predicts the fourth. Errors are reported on the original scale. Refit on all plots for the two example stands. Multiply density by hectares and the supplied dry-mass carbon fraction.

## Interpretation and limits

All 36 plots were simulated using a power relationship. The back-transformed estimates represent a conditional median under symmetric log errors. The carbon fraction is an illustrative assumption. Field use requires local allometry, independent plots, uncertainty analysis and checks for extrapolation.

Author · Cedric Singa
