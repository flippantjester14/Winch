#implements utility functions
from enum import Enum, auto

class Status(Enum):
    """Enumeration to define various status codes."""
    TRUE = auto()
    SUCCESS = auto()
    INPROGRESS = auto()
    COMPLETE = auto()
    FALSE = auto()
    FAIL = auto()
    ERROR = auto()

class WinchUtils:
    """
    Utility class for winch operations.
    """
    @staticmethod
    def state_function(states_enum, function_list, state_functions_dict, instance):
        """
        Dynamically assigns state-to-function mappings in a dictionary.

        Args:
            states_enum (Enum): Enum defining the states.
            function_list (list[str]): List of function names corresponding to states.
            state_functions_dict (dict): Dictionary to populate with state-function mappings.
            instance (object): The instance containing the functions to be mapped.

        Raises:
            ValueError: If the number of states and functions do not match.
            AttributeError: If a function name in `function_list` is not found in `instance`.
        """
        # Validate that the number of states matches the number of functions
        if len(states_enum) != len(function_list):
            raise ValueError("The number of states and functions do not match.")

        # Iterate and assign functions to states
        for state, func_name in zip(states_enum, function_list):
            try:
                # Dynamically fetch the method from the instance and map it
                state_functions_dict[state] = getattr(instance, func_name)
            except AttributeError:
                raise AttributeError(
                    f"The function '{func_name}' is not found in the provided instance '{instance.__class__.__name__}'."
                )
