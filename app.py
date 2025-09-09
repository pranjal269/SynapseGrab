# app.py - updated /run handler (patch)
from flask import Flask, render_template, request, jsonify
from synapse_agent import SynapseAgent, create_scenarios
import json
import traceback
from datetime import datetime

app = Flask(__name__, static_folder="static", template_folder="templates")

scenarios = create_scenarios()
agent = SynapseAgent()


def extract_resolution_data(chain: list) -> dict:
    """Extract structured resolution data from reasoning chain for summary display"""
    resolution_data = {
        "scenario_type": None,
        "total_actions": 0,
        "key_outcomes": [],
        "final_status": None
    }
    
    for entry in chain:
        entry_type = entry.get("type")
        data = entry.get("data")
        
        if entry_type == "HEADER" and isinstance(data, dict):
            resolution_data["scenario_type"] = data.get("scenario")
        
        elif entry_type == "ACTION":
            resolution_data["total_actions"] += 1
            action_name = data.get("action", "") if isinstance(data, dict) else ""
            if action_name:
                resolution_data["key_outcomes"].append({
                    "action": action_name.replace("_", " ").title(),
                    "type": "action"
                })
        
        elif entry_type == "OBSERVATION" and isinstance(data, dict):
            # Extract key results from observations
            if "resolution_time" in data:
                resolution_data["resolution_time"] = data["resolution_time"]
            if "case_closed" in data and data["case_closed"]:
                resolution_data["final_status"] = "Case Closed Successfully"
            if "customer_refund" in data:
                resolution_data["key_outcomes"].append({
                    "action": f"Customer Refund: {data['customer_refund']}",
                    "type": "outcome"
                })
            if "driver_status" in data:
                resolution_data["key_outcomes"].append({
                    "action": f"Driver Status: {data['driver_status']}",
                    "type": "outcome"
                })
        
        elif entry_type == "FINAL_ANSWER":
            resolution_data["final_status"] = "Resolution Complete"
    
    return resolution_data


def format_reasoning_chain(chain: list) -> str:
    lines = []
    index = 1
    for entry in chain:
        t = entry.get("type")
        d = entry.get("data")
        if t == "HEADER":
            lines.append("========================================")
            lines.append("COMPLETE REASONING CHAIN")
            lines.append("========================================")
            # header might be dict
            if isinstance(d, dict):
                for k, v in d.items():
                    lines.append(f"- {k}: {v}")
            else:
                lines.append(str(d))
            lines.append("")
        elif t == "THOUGHT":
            lines.append(f"{index}. THOUGHT: {d}")
            index += 1
        elif t == "ACTION":
            action = d.get("action")
            action_input = d.get("input")
            pretty_input = json.dumps(action_input, indent=2)
            lines.append(f"{index}. ACTION: {action} -> {pretty_input}")
            index += 1
        elif t == "OBSERVATION":
            obs_pretty = json.dumps(d, indent=2)
            lines.append(f"{index}. OBSERVATION: {obs_pretty}")
            index += 1
        elif t == "FINAL_ANSWER":
            lines.append(f"{index}. FINAL ANSWER: {d}")
            index += 1
        else:
            lines.append(f"{index}. {t}: {d}")
            index += 1
    return "\n".join(lines)


@app.route("/", methods=["GET"])
def index():
    options = {k: scenarios[k].scenario_type for k in scenarios}
    return render_template("index.html", options=options)


@app.route("/run", methods=["POST"])
def run_scenario():
    payload = request.json or {}
    scenario_key = payload.get("scenario")
    priority = payload.get("priority")
    verbose = bool(payload.get("verbose"))
    demo_mode = bool(payload.get("demo_mode"))

    if not scenario_key or scenario_key not in scenarios:
        return jsonify({"error": "Invalid or missing scenario"}), 400

    scenario = scenarios[scenario_key]
    if priority:
        scenario.priority = priority

    try:
        # Record precise start time for consistent reporting
        execution_start = datetime.now()
        start_time_str = execution_start.strftime("%Y-%m-%d %H:%M:%S")

        # Run the scenario
        result = agent.process_scenario(scenario, verbose=verbose)

        # Calculate precise execution duration
        execution_end = datetime.now()
        duration_seconds = (execution_end - execution_start).total_seconds()
        duration_str = f"{duration_seconds:.1f} seconds"
        completion_time_str = execution_end.strftime("%Y-%m-%d %H:%M:%S")

        # Extract the final resolution data for structured summary
        final_resolution_data = extract_resolution_data(result.get("reasoning_chain", []))
        
        clean_output = format_reasoning_chain(result.get("reasoning_chain", []))

        response = {
            "success": True,
            "scenario": result.get("scenario"),
            "iterations": result.get("iterations"),
            "start_time": start_time_str,
            "completion_time": completion_time_str,
            "execution_duration": duration_str,
            "reasoning_chain": result.get("reasoning_chain"),
            "clean_output": clean_output,
            "resolution_summary": final_resolution_data
        }
        return jsonify(response)
    except Exception as e:
        tb = traceback.format_exc()
        # log to server terminal
        print("Error during /run:", tb)
        # return JSON error so the frontend can display it
        return jsonify({"error": "Server error while running scenario", "exception": str(e), "traceback": tb}), 500



if __name__ == "__main__":
    app.run(debug=True, port=8000)



# # app.py
# from flask import Flask, render_template, request, jsonify
# from synapse_agent_cli import SynapseAgent, create_scenarios
# import json

# app = Flask(__name__, static_folder="static", template_folder="templates")

# scenarios = create_scenarios()
# agent = SynapseAgent()


# def format_reasoning_chain(chain: list) -> str:
#     """Return a clean, numbered/bulleted string from reasoning_chain entries."""
#     lines = []
#     # Header if exists
#     index = 1
#     for entry in chain:
#         t = entry.get("type")
#         d = entry.get("data")
#         if t == "HEADER":
#             lines.append("========================================")
#             lines.append("COMPLETE REASONING CHAIN")
#             lines.append("========================================")
#             lines.append(d)
#             lines.append("")  # blank line
#         elif t == "THOUGHT":
#             lines.append(f"{index}. THOUGHT: {d}")
#             index += 1
#         elif t == "ACTION":
#             action = d.get("action")
#             action_input = d.get("input")
#             pretty_input = json.dumps(action_input, indent=2)
#             lines.append(f"{index}. ACTION: {action} -> {pretty_input}")
#             index += 1
#         elif t == "OBSERVATION":
#             obs_pretty = json.dumps(d, indent=2)
#             lines.append(f"{index}. OBSERVATION: {obs_pretty}")
#             index += 1
#         elif t == "FINAL_ANSWER":
#             lines.append(f"{index}. FINAL ANSWER: {d}")
#             index += 1
#         else:
#             # any other entry types
#             lines.append(f"{index}. {t}: {d}")
#             index += 1
#     # Add execution summary footer
#     return "\n".join(lines)


# @app.route("/", methods=["GET"])
# def index():
#     # send scenario keys and friendly names to frontend
#     options = {k: scenarios[k].scenario_type for k in scenarios}
#     return render_template("index.html", options=options)


# @app.route("/run", methods=["POST"])
# def run_scenario():
#     payload = request.json or {}
#     scenario_key = payload.get("scenario")
#     priority = payload.get("priority")
#     verbose = bool(payload.get("verbose"))
#     demo_mode = bool(payload.get("demo_mode"))

#     if not scenario_key or scenario_key not in scenarios:
#         return jsonify({"error": "Invalid or missing scenario"}), 400

#     scenario = scenarios[scenario_key]
#     if priority:
#         scenario.priority = priority

#     # Run the agent (synchronously)
#     result = agent.process_scenario(scenario, verbose=verbose, demo_mode=demo_mode)

#     clean_output = format_reasoning_chain(result.get("reasoning_chain", []))

#     response = {
#         "success": True,
#         "scenario": result.get("scenario"),
#         "iterations": result.get("iterations"),
#         "start_time": result.get("start_time"),
#         "completion_time": result.get("completion_time"),
#         "reasoning_chain": result.get("reasoning_chain"),
#         "clean_output": clean_output
#     }
#     return jsonify(response)


# if __name__ == "__main__":
#     app.run(debug=True)
