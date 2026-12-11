# CEE 6200 Final Project: Friant-Kern Canal Rehabilitation

## 1. Project Overview

This project evaluates the benefits of Friant-Kern Canal (FKC) rehabilitation under historical hydrologic variability using CALFEWS.
Focusing three research quesrion: 
- (1) How does rehabilitation affect long-term Friant water deliveries? 
- (2) How do delivery benefits and the corresponding utilization of the rehabilitation vary across hydrologic conditions? 
- (3) How does increased conveyance capacity influence district-level water management operations and the Millerton Reservoir storage?

## 2. Model Setup

Follow the original CALFEWS `README.md` for software requirements, environment setup, and model compilation.

The simulations were conducted on Hopper.

## 3. Simulation Settings

Two infrastructure scenarios were considered:

- `baseline_wy2017`: Existing canal capacity.
- `FKC_capacity_rehab_full`: Full canal rehabilitation capacity (estimates).

Both scenarios were evaluated using historical hydrologic observations (CDEC, WY 1906-2016) and five random seeds (1001–1005).

The scenario configurations are located in `calfews_src/scenarios/`.

The corresponding `runtime_params.ini` files are provided in `CEE6200_project/results/`. The original SLURM script used for six parallel simulations is also included. 

## 4. Simulation Outputs

Due to GitHub's file size limit, the ten simulation output files (`results.hdf5`) are provided in `CEE6200_final_results.tar.gz` sa a compressed file.

## 5. Analysis Workflow

ALl the relative code file, final figures, and computed result files are all in folder CEE6200_project
Earlier exploratory analyses are stored in `archive/` and are not required for the final analysis.