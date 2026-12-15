import csv

def export_results_to_csv(results, filepath):
    """
    Export RuleResult list to CSV file
    """
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        # header
        writer.writerow([
            "rule_id",
            "status",
            "message",
            "element_id"
        ])

        # data
        for r in results:
            writer.writerow([
                r.rule_id,
                r.status,
                r.message,
                r.element_id
            ])
