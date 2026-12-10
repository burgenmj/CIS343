# start AI code
set -uo pipefail

declare -a RESULTS=()
PASSED=0
FAILED=0

GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RESET='\033[0m'

run_test() {
    local name="$1"
    local expected="$2"
    shift 2

    echo
    echo -e "${CYAN}========================================${RESET}"
    echo -e "${CYAN} $name${RESET}"
    echo -e "${CYAN}========================================${RESET}"

    "$@"
    local actual=$?

    if (( actual == expected )); then
        echo -e "${GREEN}PASS: $name (exit code: $actual)${RESET}"
        RESULTS+=("PASS|$name|Exit code: $actual")
        ((PASSED+=1))
    else
        echo -e "${RED}FAIL: $name (expected: $expected, got: $actual)${RESET}"
        RESULTS+=("FAIL|$name|Expected: $expected, Got: $actual")
        ((FAILED+=1))
    fi
}

# ----------------------------------------
# Lab tests
# ----------------------------------------

run_test "Lab01" 0 python lab1/run_tests.py

run_test "Lab02" 0 python lab2/run_tests.py

run_test "Lab03" 0 python lab3/run_tests.py

# Lab04 Test 1: Expected syntax error (exit code 65)
run_test "Lab04 - Handout Test 1 (Expected Error 65)" 65 \
    python ../src/eezee.py lab4/inputs/handout_test_1.ez

# Lab04 Test 2: Expected successful execution
run_test "Lab04 - Handout Test 2" 0 \
    python ../src/eezee.py lab4/inputs/handout_test_2.ez

run_test "Lab05" 0 python lab5/run_tests.py

run_test "Lab06" 0 python lab6/run_tests.py

# ----------------------------------------
# Final summary
# ----------------------------------------

echo
echo -e "${CYAN}========================================${RESET}"
echo -e "${CYAN}           FINAL TEST SUMMARY           ${RESET}"
echo -e "${CYAN}========================================${RESET}"

for result in "${RESULTS[@]}"; do
    IFS='|' read -r status name details <<< "$result"

    if [[ "$status" == "PASS" ]]; then
        echo -e "${GREEN}[PASS]${RESET} $name ($details)"
    else
        echo -e "${RED}[FAIL]${RESET} $name ($details)"
    fi
done

echo
echo "Total tests: $((PASSED + FAILED))"
echo -e "${GREEN}Passed: $PASSED${RESET}"
echo -e "${RED}Failed: $FAILED${RESET}"

if (( FAILED > 0 )); then
    echo -e "\n${YELLOW}Some tests failed. Review the output above.${RESET}"
    exit 1
else
    echo -e "\n${GREEN}All tests passed!${RESET}"
    exit 0
fi

# end AI code