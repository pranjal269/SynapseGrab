# Project Synapse - Working Prototype (menu-driven for VS Code)
# synapse_agent.py - Main CLI Application (interactive mode available)
import argparse
import json
import sys
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
# -------------------------
# Simulated LLM Response (for demonstration without API)
# -------------------------
class MockLLM:
    """Mock LLM for demonstration purposes - simulates reasoning and tool selection"""

    def __init__(self):
        self.call_count = 0

    def generate_response(self, scenario_text: str, available_tools: List[str], context: Dict) -> Dict[str, Any]:

        self.call_count += 1

        # Combine description + context into a single searchable string
        combined = ""
        if scenario_text:
            combined += str(scenario_text) + " "
        try:
            combined += json.dumps(context)
        except Exception:
            combined += str(context)

        text = combined.lower()

        # Robust keyword matching for each demo scenario
        restaurant_keywords = (
            "restaurant", "rest_", "kitchen", "prep", "prep_time", "prep time",
            "overload", "surge", "dinner", "good eats", "prep_time_minutes"
        )
        packaging_keywords = (
            "packaging", "packaging_dispute", "spilled", "seal", "sealed",
            "drink", "packaging fault", "spillage", "spill"
        )
        recipient_keywords = (
            "recipient", "unavailable", "office", "locker", "high value",
            "valuable", "package", "recipient_unavailable"
        )

        if any(k in text for k in restaurant_keywords):
            return self._handle_restaurant_delay(available_tools, context)

        if any(k in text for k in packaging_keywords):
            return self._handle_packaging_dispute(available_tools, context)

        if any(k in text for k in recipient_keywords):
            return self._handle_recipient_unavailable(available_tools, context)

        # fallback
        return {"thought": "I don't recognize this scenario type", "action": None, "final_answer": "Unable to process scenario"}


    def _handle_restaurant_delay(self, tools: List[str], context: Dict) -> Dict[str, Any]:
        if self.call_count == 1:
            return {
                "thought": "I detected a 40-minute restaurant delay. This is critical - I need to take immediate action to maintain customer satisfaction while optimizing operations. Let me start by checking the merchant status to confirm the delay.",
                "action": "check_merchant_status",
                "action_input": {"merchant_id": context.get("merchant_id", "rest_001")}
            }
        elif self.call_count == 2:
            return {
                "thought": "Confirmed 40-minute delay. This requires a multi-pronged approach: 1) Proactively notify customer with compensation, 2) Optimize driver time, 3) Offer alternatives. Starting with customer notification.",
                "action": "notify_customer",
                "action_input": {
                    "customer_id": context.get("customer_id", "cust_456"),
                    "message": "Your order has an unexpected 40-min delay due to high restaurant demand. We sincerely apologize!",
                    "compensation": "15% voucher"
                }
            }
        elif self.call_count == 3:
            return {
                "thought": "Customer notified and compensated. Now I need to optimize the driver's time - they shouldn't sit idle for 40 minutes. Let me reassign them to a quick nearby delivery.",
                "action": "re_route_driver",
                "action_input": {"driver_id": context.get("driver_id", "drv_789"), "assignment": "quick_nearby_delivery"}
            }
        elif self.call_count == 4:
            return {
                "thought": "Driver optimized. For high-impact scenarios like this, I should also provide alternative restaurant options to give the customer choice.",
                "action": "get_nearby_merchants",
                "action_input": {"location": "customer_location", "cuisine_type": "similar", "max_prep_time": 15}
            }
        else:
            return {
                "thought": "All actions completed successfully. Customer informed and compensated, driver productivity optimized, alternatives provided.",
                "final_answer": "COMPREHENSIVE SOLUTION EXECUTED:\n\nCustomer Communication: Proactively notified about delay + 15% compensation voucher\nDriver Optimization: Reassigned to 8-minute nearby delivery (15% efficiency gain)\nAlternative Options: Found 2 nearby restaurants with <15min prep time\nOperational Excellence: Transformed disruption into proactive service excellence\n\nResult: Customer satisfaction maintained, driver productivity optimized, problem resolved autonomously."
            }

    def _handle_packaging_dispute(self, tools: List[str], context: Dict) -> Dict[str, Any]:
        if self.call_count == 1:
            return {
                "thought": "Packaging dispute detected at delivery point. This is sensitive - I need to gather evidence objectively before making any decisions. Let me initiate the mediation flow.",
                "action": "initiate_mediation_flow",
                "action_input": {"customer_id": context.get("customer_id", "cust_123"), "driver_id": context.get("driver_id", "drv_456")}
            }
        elif self.call_count == 2:
            return {
                "thought": "Mediation interface active. Now I need to collect objective evidence from both parties to determine fault fairly.",
                "action": "collect_evidence",
                "action_input": {
                    "evidence_type": "photos_and_questionnaire",
                    "questions": {
                        "driver": "Was the bag sealed by the merchant when you picked it up?",
                        "customer": "Was the seal intact when the driver handed it to you?"
                    }
                }
            }
        elif self.call_count == 3:
            return {
                "thought": "Evidence collected. Analysis shows: bag was sealed, seal was intact on handover. This indicates merchant packaging fault, not driver handling. I can now execute fair resolution.",
                "action": "analyze_evidence",
                "action_input": {"evidence_data": "sealed_bag_intact_seal_merchant_fault"}
            }
        elif self.call_count == 4:
            return {
                "thought": "Evidence analysis confirms merchant fault. I'll now execute multi-step resolution: refund customer, clear driver, notify merchant.",
                "action": "execute_resolution",
                "action_input": {
                    "customer_action": "instant_refund",
                    "driver_action": "exonerate",
                    "merchant_action": "packaging_feedback"
                }
            }
        else:
            return {
                "thought": "Dispute resolved fairly and efficiently using evidence-based decision making.",
                "final_answer": "DISPUTE RESOLVED SUCCESSFULLY:\n\nEvidence Collection: Photos + questionnaire from both parties\nObjective Analysis: Determined merchant packaging fault based on data\nFair Resolution: Customer refunded, driver cleared of fault\nImprovement Loop: Merchant notified with specific packaging feedback\n\nResult: Fair outcome for all parties, dispute resolved in <2 minutes, relationship preserved."
            }

    def _handle_recipient_unavailable(self, tools: List[str], context: Dict) -> Dict[str, Any]:
        # Example short flow for recipient unavailable
        if self.call_count == 1:
            return {
                "thought": "Recipient unavailable at office. High-value package requires safe handling. Start by attempting contact and checking alternatives.",
                "action": "contact_recipient_via_chat",
                "action_input": {"recipient_id": context.get("recipient_id", "user_890")}
            }
        elif self.call_count == 2:
            return {
                "thought": "No immediate response. Recommend secure hold and locate nearby locker or safe drop-off.",
                "action": "find_nearby_locker",
                "action_input": {"location": "office_building", "max_distance_km": 1}
            }
        elif self.call_count == 3:
            return {
                "thought": "Locker found and reserved. Notify both recipient and driver, and schedule secure pickup.",
                "action": "notify_passenger_and_driver",
                "action_input": {"recipient_id": context.get("recipient_id", "user_890"), "driver_id": context.get("driver_id", "drv_234")}
            }
        else:
            return {
                "thought": "High-value package secured and notifications sent.",
                "final_answer": "RECIPIENT UNAVAILABLE FLOW COMPLETED:\n\nAttempts made to contact recipient\nNearby secure locker reserved\nNotifications sent to recipient and driver\n\nResult: Package secured safely, driver cleared to leave package in secured locker."
            }

# -------------------------
# Logistics Tools Simulation
# -------------------------
class LogisticsToolkit:
    """Simulated Grab logistics APIs for demonstration"""

    def check_merchant_status(self, merchant_id: str) -> Dict[str, Any]:
        print(f"Calling check_merchant_status(merchant_id='{merchant_id}')")
        time.sleep(0.5)
        result = {
            "merchant_id": merchant_id,
            "prep_time_minutes": 40,
            "status": "overloaded",
            "queue_length": 12,
            "capacity_utilization": "95%",
            "estimated_completion": "18:45"
        }
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def notify_customer(self, customer_id: str, message: str, compensation: str = None) -> Dict[str, Any]:
        print(f"Calling notify_customer(customer_id='{customer_id}', message='{message[:50]}...', compensation='{compensation}')")
        time.sleep(0.3)
        result = {
            "notification_sent": True,
            "customer_id": customer_id,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "compensation_applied": compensation,
            "customer_response": "acknowledged",
            "satisfaction_score": 8.5
        }
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def re_route_driver(self, driver_id: str, assignment: str) -> Dict[str, Any]:
        print(f"Calling re_route_driver(driver_id='{driver_id}', assignment='{assignment}')")
        time.sleep(0.4)
        result = {
            "driver_id": driver_id,
            "new_assignment": "Delivery #D789 - 0.8km away",
            "estimated_completion": "8 minutes",
            "efficiency_gain": "15%",
            "driver_earnings_impact": "+$3.50",
            "status": "accepted"
        }
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def get_nearby_merchants(self, location: str, cuisine_type: str, max_prep_time: int) -> List[Dict]:
        print(f"Calling get_nearby_merchants(location='{location}', cuisine='{cuisine_type}', max_prep={max_prep_time}min)")
        time.sleep(0.6)
        result = [
            {
                "name": "FastBites Cafe",
                "prep_time_minutes": 12,
                "distance_km": 0.3,
                "rating": 4.5,
                "cuisine_match": "95%",
                "availability": "immediate"
            },
            {
                "name": "QuickEats Express",
                "prep_time_minutes": 8,
                "distance_km": 0.5,
                "rating": 4.2,
                "cuisine_match": "87%",
                "availability": "immediate"
            }
        ]
        print(f"Result: Found {len(result)} alternatives:")
        for merchant in result:
            print(f"   - {merchant['name']}: {merchant['prep_time_minutes']}min prep, {merchant['distance_km']}km away")
        return result

    def initiate_mediation_flow(self, customer_id: str, driver_id: str) -> Dict[str, Any]:
        print(f"Calling initiate_mediation_flow(customer='{customer_id}', driver='{driver_id}')")
        time.sleep(0.4)
        result = {
            "mediation_id": f"MED_{int(time.time())}",
            "status": "active",
            "customer_connected": True,
            "driver_connected": True,
            "interface": "synchronized",
            "order_paused": True
        }
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def collect_evidence(self, evidence_type: str, questions: Dict) -> Dict[str, Any]:
        print(f"Calling collect_evidence(type='{evidence_type}')")
        time.sleep(0.8)
        result = {
            "photos_collected": 4,
            "responses": {
                "driver": "Yes, bag was sealed by merchant",
                "customer": "Yes, seal was intact when handed over"
            },
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "evidence_quality": "high",
            "completion_rate": "100%"
        }
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def analyze_evidence(self, evidence_data: str) -> Dict[str, Any]:
        print(f"Calling analyze_evidence(data='{evidence_data}')")
        time.sleep(0.5)
        result = {
            "fault_determination": "merchant_packaging",
            "confidence_level": "95%",
            "reasoning": "Bag sealed at pickup, seal intact at delivery - packaging insufficient",
            "recommendation": "refund_customer_clear_driver",
            "merchant_feedback_required": True
        }
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def execute_resolution(self, customer_action: str, driver_action: str, merchant_action: str) -> Dict[str, Any]:
        print(f"Calling execute_resolution(customer='{customer_action}', driver='{driver_action}', merchant='{merchant_action}')")
        time.sleep(0.6)
        result = {
            "customer_refund": "$12.50 processed",
            "driver_status": "cleared - no penalty",
            "merchant_notification": "packaging improvement feedback sent",
            "resolution_time": "2.3 minutes",
            "all_parties_notified": True,
            "case_closed": True
        }
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def contact_recipient_via_chat(self, recipient_id: str) -> Dict[str, Any]:
        print(f"Calling contact_recipient_via_chat(recipient_id='{recipient_id}')")
        time.sleep(0.4)
        result = {"recipient_id": recipient_id, "contact_attempts": 1, "response": "no_answer"}
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def find_nearby_locker(self, location: str, max_distance_km: int) -> Dict[str, Any]:
        print(f"Calling find_nearby_locker(location='{location}', max_distance_km={max_distance_km})")
        time.sleep(0.5)
        result = {"locker_id": "LKR_42", "distance_km": 0.6, "reserved": True}
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

    def notify_passenger_and_driver(self, recipient_id: str, driver_id: str) -> Dict[str, Any]:
        print(f"Calling notify_passenger_and_driver(recipient_id='{recipient_id}', driver_id='{driver_id}')")
        time.sleep(0.4)
        result = {"recipient_notified": True, "driver_notified": True}
        print(f"Result: {json.dumps(result, indent=2)}")
        return result

# -------------------------
# Core agent and scenario classes
# -------------------------
@dataclass
class DisruptionScenario:
    scenario_type: str
    description: str
    context: Dict[str, Any]
    priority: str = "normal"

class SynapseAgent:
    """Main Project Synapse Agent using ReAct framework"""

    def __init__(self):
        self.llm = MockLLM()
        self.toolkit = LogisticsToolkit()
        self.max_iterations = 6
        # changed reasoning_chain to structured list of dicts: {"type": "...", "data": ...}
        self.reasoning_chain: List[Any] = []

    def process_scenario(self, scenario: DisruptionScenario, verbose: bool = False) -> Dict[str, Any]:
        """Process delivery disruption using ReAct framework"""

        print("\n" + "="*80)
        print("PROJECT SYNAPSE - AGENTIC LAST-MILE COORDINATOR")
        print("="*80)
        print(f"Scenario: {scenario.scenario_type}")
        print(f"Description: {scenario.description}")
        print(f"Priority: {scenario.priority.upper()}")
        print(f"Start Time: {datetime.now().strftime('%H:%M:%S')}")
        print("="*80)

        available_tools = self._get_available_tools()
        iteration = 0
        context = scenario.context.copy()
        self.reasoning_chain = []
        self.llm.call_count = 0  # reset LLM state for this run

        # add a header entry to reasoning_chain
        header = {
            "type": "HEADER",
            "data": {
                "scenario": scenario.scenario_type,
                "description": scenario.description,
                "priority": scenario.priority,
                "start_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }
        self.reasoning_chain.append(header)

        while iteration < self.max_iterations:
            iteration += 1
            print(f"\nREASONING CYCLE {iteration}")
            print("-" * 50)

            response = self.llm.generate_response(scenario.description, available_tools, context)

            if "thought" in response:
                print(f"THOUGHT: {response['thought']}")
                self.reasoning_chain.append({"type": "THOUGHT", "data": response['thought']})

            if "final_answer" in response:
                print("\nFINAL ANSWER:")
                print(response["final_answer"])
                self.reasoning_chain.append({"type": "FINAL_ANSWER", "data": response["final_answer"]})
                break

            if "action" in response and response["action"]:
                action_name = response["action"]
                action_input = response.get("action_input", {})

                print(f"ACTION: {action_name}")
                print(f"INPUT: {json.dumps(action_input, indent=2)}")

                observation = self._execute_tool(action_name, action_input)

                print("OBSERVATION: Tool execution completed")
                # preserve record structure: ACTION includes input, OBSERVATION stores tool return
                self.reasoning_chain.append({"type": "ACTION", "data": {"action": action_name, "input": action_input}})
                self.reasoning_chain.append({"type": "OBSERVATION", "data": observation})

                context.update({"last_observation": observation})

            time.sleep(0.8)

        result = {
            "scenario": scenario.scenario_type,
            "success": True,
            "iterations": iteration,
            "reasoning_chain": self.reasoning_chain,
            "completion_time": datetime.now().strftime('%H:%M:%S')
        }

        # If verbose requested, print reasoning chain in structured numbered form (no emojis)
        if verbose:
            print("\n" + "="*40)
            print("COMPLETE REASONING CHAIN:")
            print("="*40)
            idx = 1
            for step in self.reasoning_chain:
                stype = step.get("type")
                sdata = step.get("data")
                if stype == "HEADER":
                    print("--------- HEADER ---------")
                    for k, v in sdata.items():
                        print(f"- {k}: {v}")
                    print("--------------------------")
                elif stype == "THOUGHT":
                    print(f"{idx}. THOUGHT: {sdata}")
                    idx += 1
                elif stype == "ACTION":
                    act = sdata.get("action")
                    ain = sdata.get("input")
                    print(f"{idx}. ACTION: {act} -> {json.dumps(ain, indent=2)}")
                    idx += 1
                elif stype == "OBSERVATION":
                    print(f"{idx}. OBSERVATION: {json.dumps(sdata, indent=2)}")
                    idx += 1
                elif stype == "FINAL_ANSWER":
                    print(f"{idx}. FINAL ANSWER: {sdata}")
                    idx += 1
                else:
                    print(f"{idx}. {stype}: {sdata}")
                    idx += 1

        return result

    def _get_available_tools(self) -> List[str]:
        return [
            "check_merchant_status", "notify_customer", "re_route_driver",
            "get_nearby_merchants", "initiate_mediation_flow", "collect_evidence",
            "analyze_evidence", "execute_resolution", "contact_recipient_via_chat",
            "suggest_safe_drop_off", "find_nearby_locker", "check_traffic",
            "calculate_alternative_route", "notify_passenger_and_driver"
        ]

    def _execute_tool(self, tool_name: str, tool_input: Dict) -> Dict[str, Any]:
        if hasattr(self.toolkit, tool_name):
            method = getattr(self.toolkit, tool_name)
            return method(**tool_input)
        else:
            return {"error": f"Tool '{tool_name}' not found"}

# -------------------------
# Scenarios factory and interactive menu
# -------------------------
def create_scenarios() -> Dict[str, DisruptionScenario]:
    return {
        "restaurant_delay": DisruptionScenario(
            scenario_type="Restaurant Overload Crisis",
            description="Order placed at 'Good Eats Cafe' but kitchen prep time is 40 minutes due to unexpected surge in demand during dinner rush",
            context={
                "merchant_id": "rest_001",
                "customer_id": "cust_456",
                "driver_id": "drv_789",
                "order_value": "$28.50",
                "customer_tier": "premium"
            },
            priority="high"
        ),
        "packaging_dispute": DisruptionScenario(
            scenario_type="At-Door Packaging Dispute",
            description="Customer claims spilled drink upon delivery. Unclear if caused by poor merchant packaging or driver handling during transport",
            context={
                "order_id": "ord_123",
                "customer_id": "cust_789",
                "driver_id": "drv_456",
                "item": "Large Thai Iced Coffee",
                "dispute_value": "$12.50"
            },
            priority="critical"
        ),
        "recipient_unavailable": DisruptionScenario(
            scenario_type="Recipient Unavailable - High Value Package",
            description="GrabExpress delivery partner arrived at office building but recipient is in important meeting, valuable package cannot be left unattended",
            context={
                "package_id": "pkg_567",
                "recipient_id": "user_890",
                "driver_id": "drv_234",
                "package_value": "$850",
                "location_type": "office_building"
            },
            priority="high"
        )
    }

def interactive_menu():
    scenarios = create_scenarios()
    keys = list(scenarios.keys())
    agent = SynapseAgent()

    while True:
        print("\n" + "="*60)
        print("PROJECT SYNAPSE - Interactive Menu")
        print("="*60)
        print("Select a scenario to run:")
        for i, k in enumerate(keys, 1):
            print(f" {i}. {k} - {scenarios[k].scenario_type}")
        print(" q. Quit")
        choice = input("\nEnter choice (number or q): ").strip().lower()

        if choice in ("q", "quit", "exit"):
            print("Exiting Project Synapse. Goodbye!")
            break

        if not choice.isdigit() or not (1 <= int(choice) <= len(keys)):
            print("Invalid choice. Please enter a valid number.")
            continue

        scenario_key = keys[int(choice) - 1]
        scenario = scenarios[scenario_key]

        # Priority
        print("\nPriority options: low, normal, high, critical")
        p = input(f"Enter priority (default {scenario.priority}): ").strip().lower()
        if p in ("low", "normal", "high", "critical"):
            scenario.priority = p
        else:
            print(f"Using default priority: {scenario.priority}")

        # Verbose
        v = input("Verbose output? (y/N): ").strip().lower()
        verbose = v == "y"

        # Demo mode (keeps for compatibility)
        d = input("Demo mode? (y/N): ").strip().lower()
        demo_mode = d == "y"

        # Run the scenario
        try:
            result = agent.process_scenario(scenario, verbose=verbose)
            print("\n" + "="*40)
            print("EXECUTION SUMMARY")
            print("="*40)
            print(f"Scenario: {result['scenario']}")
            print(f"Success: {result['success']}")
            print(f"Iterations: {result['iterations']}")
            print(f"Completion time: {result['completion_time']}")
        except Exception as e:
            print(f"Error while running scenario: {e}")

        cont = input("\nRun another scenario? (Y/n): ").strip().lower()
        if cont == "n":
            print("Done. Exiting Project Synapse.")
            break

# -------------------------
# Main: support both CLI args and interactive mode
# -------------------------
def main():
    parser = argparse.ArgumentParser(
        description="Project Synapse - Agentic Last-Mile Coordinator",
        epilog="Run without arguments to use interactive menu in VS Code / terminal"
    )

    scenarios = create_scenarios()

    parser.add_argument(
        "--scenario",
        required=False,
        choices=list(scenarios.keys()),
        default=None,
        help="Type of delivery disruption scenario to process (if omitted, interactive menu is launched)"
    )

    parser.add_argument(
        "--priority",
        choices=["low", "normal", "high", "critical"],
        default=None,
        help="Override scenario priority level"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable detailed reasoning chain output"
    )

    parser.add_argument(
        "--demo-mode",
        action="store_true",
        help="Run in demonstration mode with enhanced output"
    )

    args = parser.parse_args()

    # If no scenario supplied through CLI, launch interactive menu (best for VS Code)
    if not args.scenario:
        interactive_menu()
        return

    # CLI mode: run single scenario and exit
    agent = SynapseAgent()
    scenario = scenarios[args.scenario]
    if args.priority:
        scenario.priority = args.priority

    try:
        result = agent.process_scenario(scenario, verbose=args.verbose)

        print("\n" + "="*80)
        print("EXECUTION SUMMARY")
        print("="*80)
        print(f"Scenario: {result['scenario']}")
        print(f"Success: {result['success']}")
        print(f"Iterations: {result['iterations']}")
        print(f"Completion: {result['completion_time']}")

        if args.verbose:
            print("\nCOMPLETE REASONING CHAIN:")
            print("-" * 50)
            idx = 1
            for step in agent.reasoning_chain:
                stype = step.get("type")
                sdata = step.get("data")
                if stype == "HEADER":
                    print("--------- HEADER ---------")
                    for k, v in sdata.items():
                        print(f"- {k}: {v}")
                    print("--------------------------")
                elif stype == "THOUGHT":
                    print(f"{idx}. THOUGHT: {sdata}")
                    idx += 1
                elif stype == "ACTION":
                    act = sdata.get("action")
                    ain = sdata.get("input")
                    print(f"{idx}. ACTION: {act} -> {json.dumps(ain, indent=2)}")
                    idx += 1
                elif stype == "OBSERVATION":
                    print(f"{idx}. OBSERVATION: {json.dumps(sdata, indent=2)}")
                    idx += 1
                elif stype == "FINAL_ANSWER":
                    print(f"{idx}. FINAL ANSWER: {sdata}")
                    idx += 1
                else:
                    print(f"{idx}. {stype}: {sdata}")
                    idx += 1

        print("\nPROJECT SYNAPSE RUN COMPLETED SUCCESSFULLY!")

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
