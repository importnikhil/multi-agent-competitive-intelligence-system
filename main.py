from src.pipeline import run_ci_pipeline
from src.evaluator import build_evaluation_dataframe


def run_and_print(company_name: str):
    print(f"\nRunning pipeline for {company_name}...\n")

    state = run_ci_pipeline(company_name)

    print(f"\nFinal Brief for {company_name}:\n")
    print(state.final_brief)

    print(f"\nValidation Report for {company_name}:\n")
    print(state.validation_result.findings["validation_report"])

    return state


def main():
    print("\nMulti-Agent Competitive Intelligence System")
    print("------------------------------------------")
    print("Running required demo companies first: Nvidia and Databricks")

    completed_states = []

    nvidia_state = run_and_print("Nvidia")
    completed_states.append(nvidia_state)

    databricks_state = run_and_print("Databricks")
    completed_states.append(databricks_state)

    while True:
        user_choice = input("\nDo you want to analyze another company? (yes/no): ").strip().lower()

        if user_choice in ["no", "n"]:
            break

        if user_choice in ["yes", "y"]:
            company_name = input("Enter company name: ").strip()

            if not company_name:
                print("Company name cannot be empty.")
                continue

            extra_state = run_and_print(company_name)
            completed_states.append(extra_state)

        else:
            print("Please enter yes or no.")

    evaluation_df = build_evaluation_dataframe(completed_states)

    print("\nFinal Evaluation Scorecard:\n")
    print(evaluation_df)

    print("\nRun complete.")


if __name__ == "__main__":
    main()