#implements utility functions
from enum import Enum, auto

class Status(Enum):
    TRUE = auto()
    SUCCESS = auto()
    INPROGRESS = auto()
    COMPLETE = auto()
    FALSE = auto()
    FAIL = auto()
    ERROR = auto()

class WinchUtils:

    @staticmethod
    def state_function(states_enum, function_list, state_functions_dict, instance):
        """Assigns each state to its corresponding function in the dictionary."""
        # Check that the lengths of the enum and function list are the same
        if len(states_enum) != len(function_list):
            raise ValueError("The number of states and functions do not match.")

        # Iterate over enum and function list to populate the dictionary
        for state, func_name in zip(states_enum, function_list):
            # Use getattr to bind method to state in the dictionary
            state_functions_dict[state] = getattr(instance, func_name)





