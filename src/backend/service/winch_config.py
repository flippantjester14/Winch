import yaml
import os
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class MotorConfig:
    velocity_p: float
    velocity_i: float
    velocity_d: float
    qpps: int
    position_p: float
    position_i: float
    position_d: float
    position_max_I: int
    position_deadzone: int
    min_position: int
    max_position: int
    pulse_per_cm: Optional[int] = None
    pulse_per_m: Optional[int] = None
    max_speed: Optional[int] = None

@dataclass
class MotorControlConfig:
    version: str
    port_name: str
    baudrate: int
    address: int

@dataclass
class ServoConfig:
    io_pin: int
    pwm_frequency: int
    lock_state: int
    lock_angle: int
    open_state: int
    open_angle: int

@dataclass
class SwitchConfig:
    io_pin: int
    press_state: int
    debounce_time_s: float

@dataclass
class CommandBufConfig:
    length: int

@dataclass
class WinchConfig:
    length_cm: int

@dataclass
class EmergencyConfig:
    accel_mps: float
    speed_mps: float
    decel_mps: float

@dataclass
class MavConfig:
    port_name: str
    auto_reconnect: int
    msg_interval_us: int

@dataclass
class DeliveryConfig:
    wd_length_cm: int
    wd_accel_mps: float
    wd_speed_mps: float
    wd_decel_mps: float
    wu_accel_mps: float
    wu_speed_mps: float
    wu_decel_mps: float
    additional_len_cm: int

@dataclass
class HomeConfig:
    speed_step: int

@dataclass
class PickupConfig:
    wd_length_cm: int
    wd_accel_mps: float
    wd_speed_mps: float
    wd_decel_mps: float
    wu_accel_mps: float
    wu_speed_mps: float
    wu_decel_mps: float
    additional_len_cm: int

@dataclass
class StandbyConfig:
    length_cm: int
    wd_accel_mps: float
    wd_speed_mps: float
    wd_decel_mps: float
    wu_speed_step: int

@dataclass
class Config:
    m1_motor: MotorConfig
    m2_motor: MotorConfig
    motor_control: MotorControlConfig
    servo: ServoConfig
    switch: SwitchConfig
    command_buffer: CommandBufConfig
    winch: WinchConfig
    emergency: EmergencyConfig
    mavlink: MavConfig
    delivery: DeliveryConfig
    home: HomeConfig
    pickup: PickupConfig
    standby: StandbyConfig

class WinchConfigManager:
    """
    Manages the loading and parsing of winch system configurations from a YAML file.

    Args:
        config_file (str): Path to the YAML configuration file.
    """
    def __init__(self, config_file: str = "../../Tools/config/config.yaml"):
        self.config_file = config_file
        self.config = self._load_config()

    def _load_config(self):
        """
        Load configuration from the YAML file and parse it into a Config dataclass.

        Returns:
            Config: Parsed configuration object.
        """
        if not os.path.exists(self.config_file):
            print(f"Configuration file not found: {self.config_file}")

        try:
            with open(self.config_file, 'r') as file:
                data = yaml.safe_load(file)

            print("Configuration file loaded successfully.")
            return Config(
                m1_motor = MotorConfig(**data["m1_motor"]),
                m2_motor = MotorConfig(**data["m2_motor"]),
                motor_control = MotorControlConfig(**data["motor_control"]),
                servo = ServoConfig(**data["servo"]),
                switch = SwitchConfig(**data["switch"]),
                command_buffer = CommandBufConfig(**data["command_buffer"]),
                winch = WinchConfig(**data["winch"]),
                emergency = EmergencyConfig(**data["emergency"]),
                mavlink = MavConfig(**data["mavlink"]),
                delivery = DeliveryConfig(**data["delivery"]),
                home = HomeConfig(**data["home"]),
                pickup = PickupConfig(**data["pickup"]),
                standby = StandbyConfig(**data["standby"]),
            )

        except KeyError as e:
            print(f"Missing required configuration key: {e}")
        except yaml.YAMLError as e:
            print(f"Error parsing YAML file: {e}")
        except Exception as e:
            print(f"Unexpected error: {e}")

    def get_config(self):
        """
        Retrieve the parsed configuration object.

        Returns:
            Config: The parsed configuration.
        """
        if self.config is None:
            print("Configuration has not been loaded.")
        return self.config
