#!/bin/bash
#SBATCH --job-name=calfews_6parallel
#SBATCH --output=calfews_6parallel_%j.out
#SBATCH --error=calfews_6parallel_%j.err
#SBATCH --time=12:00:00
#SBATCH --mem=24G
#SBATCH --cpus-per-task=6

set -e

BASE_DIR="/home/fs01/wj253/CALFEWS-main"
PROJECT_DIR="${BASE_DIR}/CEE6200_project"
RESULTS_DIR="${PROJECT_DIR}/results"
WORK_ROOT="${PROJECT_DIR}/parallel_runs_${SLURM_JOB_ID}"
mkdir -p "$WORK_ROOT"
source ~/calfews-venv/bin/activate


run_case () {

    SEED=$1
    SCENARIO=$2
    NAME=$3

    CASE_DIR="${WORK_ROOT}/${NAME}"

    echo "=============================================="
    echo "Preparing ${NAME}"
    echo "Seed: ${SEED}"
    echo "Scenario: ${SCENARIO}"
    echo "=============================================="

    mkdir -p "$CASE_DIR"

    # Each run gets its own CALFEWS files and runtime_params.ini
    cp -r "${BASE_DIR}/calfews_src" "$CASE_DIR/"
    cp "${BASE_DIR}/run_main_cy.py" "$CASE_DIR/"
    cp "${BASE_DIR}/runtime_params.ini" "$CASE_DIR/"
    cp "${BASE_DIR}"/main_cy* "$CASE_DIR/" 2>/dev/null || true
    cp "${BASE_DIR}"/setup_cy.py "$CASE_DIR/" 2>/dev/null || true

    # Modify this run's private INI
    sed -i "s/^seed = .*/seed = \"${SEED}\"/" \
        "${CASE_DIR}/runtime_params.ini"

    sed -i "s/^scenario_name = .*/scenario_name = \"${SCENARIO}\"/" \
        "${CASE_DIR}/runtime_params.ini"

    cd "$CASE_DIR"

    echo "START ${NAME}"

    grep -E \
    "^seed|^scenario_name|^model_mode|^short_test|^flow_input" \
    runtime_params.ini

    # Run CALFEWS
    python run_main_cy.py "${NAME}" 1 1

    echo "CALFEWS finished ${NAME}"

    # Copy result into the EXISTING final directory
    if [ -f "results/${NAME}/results.hdf5" ]; then

        cp "results/${NAME}/results.hdf5" \
           "${RESULTS_DIR}/${NAME}/results.hdf5"

        echo "Saved:"
        echo "${RESULTS_DIR}/${NAME}/results.hdf5"

    else

        echo "ERROR: results.hdf5 not found for ${NAME}"
        return 1

    fi

    echo "FINISHED ${NAME}"
}


run_case 1003 baseline_wy2017 \
    seed1003_baseline \
    > "${WORK_ROOT}/seed1003_baseline.log" 2>&1 &
PID1=$!

run_case 1003 FKC_capacity_rehab_full \
    seed1003_rehab \
    > "${WORK_ROOT}/seed1003_rehab.log" 2>&1 &
PID2=$!

run_case 1004 baseline_wy2017 \
    seed1004_baseline \
    > "${WORK_ROOT}/seed1004_baseline.log" 2>&1 &
PID3=$!

run_case 1004 FKC_capacity_rehab_full \
    seed1004_rehab \
    > "${WORK_ROOT}/seed1004_rehab.log" 2>&1 &
PID4=$!

run_case 1005 baseline_wy2017 \
    seed1005_baseline \
    > "${WORK_ROOT}/seed1005_baseline.log" 2>&1 &
PID5=$!

run_case 1005 FKC_capacity_rehab_full \
    seed1005_rehab \
    > "${WORK_ROOT}/seed1005_rehab.log" 2>&1 &
PID6=$!


echo "All six CALFEWS simulations launched."



wait $PID1
wait $PID2
wait $PID3
wait $PID4
wait $PID5
wait $PID6


echo "=============================================="
echo "ALL SIX SIMULATIONS FINISHED"
echo "=============================================="

ls -lh \
"${RESULTS_DIR}/seed1003_baseline/results.hdf5" \
"${RESULTS_DIR}/seed1003_rehab/results.hdf5" \
"${RESULTS_DIR}/seed1004_baseline/results.hdf5" \
"${RESULTS_DIR}/seed1004_rehab/results.hdf5" \
"${RESULTS_DIR}/seed1005_baseline/results.hdf5" \
"${RESULTS_DIR}/seed1005_rehab/results.hdf5"