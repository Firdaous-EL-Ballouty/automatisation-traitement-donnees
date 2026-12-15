def summarize_results(results):
    summary = {
        "OK": 0,
        "WARNING": 0,
        "ERROR": 0
    }

    for r in results:
        if r.status in summary:
            summary[r.status] += 1

    if summary["ERROR"] > 0:
        global_status = "ERROR"
    elif summary["WARNING"] > 0:
        global_status = "WARNING"
    else:
        global_status = "OK"

    return summary, global_status
