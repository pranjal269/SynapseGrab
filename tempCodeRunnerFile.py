
        elif "packaging" in scenario.lower() and "dispute" in scenario.lower():
            return self._handle_packaging_dispute(available_tools, context)
        elif "recipient" in scenario.lower() and "unavailable" in scenario.lower():
            return self._handle_recipient_unavailable(available_tools, context)
        else: