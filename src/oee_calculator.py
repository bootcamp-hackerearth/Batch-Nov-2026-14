from data_collection import collect_machine_data

def calculate_oee(machine_data):

    results = {}

    for machine_id, data in machine_data.items():

        ppt = data["ppt"]
        runtime = data["runtime"]
        ideal_cycle_time = data["ideal_cycle_time"]
        total_count = data["total_count"]
        good_count = data["good_count"]

        # Availability
        availability = runtime / ppt if ppt > 0 else 0

        # Performance
        performance = (
            ideal_cycle_time * total_count / runtime
            if runtime > 0 else 0
        )

        # Quality
        quality = good_count / total_count if total_count > 0 else 0

        # OEE
        oee = availability * performance * quality

        results[machine_id] = {
            "availability": round(availability * 100, 2),
            "performance": round(performance * 100, 2),
            "quality": round(quality * 100, 2),
            "oee": round(oee * 100, 2)
        }

    return results



if __name__ == "__main__":

    results = calculate_oee(collect_machine_data("./data/Machine_Data.csv"))
    print(collect_machine_data("./data/Machine_Data.csv"))
    for val in results.values():
        print(val)