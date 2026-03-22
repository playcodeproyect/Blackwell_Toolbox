import torch

def get_hardware_status():
    if torch.cuda.is_available():
        device_name = torch.cuda.get_device_name(0)
        capability = torch.cuda.get_device_capability(0)
        return f"ACTIVE: {device_name} (sm_{capability[0]}{capability[1]})"
    return "ACTIVE: CPU MODE (NVIDIA NOT FOUND)"

print(f"--- BLACKWELL BRIDGE {get_hardware_status()} ---")