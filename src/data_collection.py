from .stop_detector import detect_stops
from .gap_detection import detect_data_gaps
from .production_calculate import calculate_total_production


def collect_machine_data(filename:str, duration_seconds=10)->dict[str,dict]:

    machine_stops = detect_stops(filename)
    machine_gaps = detect_data_gaps(filename)
    machine_production = calculate_total_production(filename)

    machine_data = {}

    for machine_id, total_count in machine_production.items():

        major_stops =0  
        for val in machine_stops[machine_id]:
            if val["type"]=="Major Stop":
                # print(val)
                major_stops +=val["duration"]

        gap_time = 0
        for val in machine_gaps[machine_id]:
            gap_time += val["duration"]

        # Machine configuration
        ideal_cycle_time = 1
        planned_stop_time = 0
        rejected_count = 1

        # Calculate PPT and runtime
        ppt = duration_seconds - planned_stop_time - gap_time
        runtime = ppt - major_stops
        good_count = total_count - rejected_count

        machine_data[machine_id] = {
            "ppt": ppt,
            "runtime": runtime,
            "ideal_cycle_time": ideal_cycle_time,
            "total_count": total_count,
            "good_count": good_count
        }

    return machine_data



if __name__ == "__main__":

    results = collect_machine_data("./data/Machine_Data.csv")
    print(results)