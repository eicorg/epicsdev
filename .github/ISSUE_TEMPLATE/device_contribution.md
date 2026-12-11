---
name: 🔌 Share a Device Configuration / Driver
about: Contributed a hardware mapping layout (ADC, camera, motor, etc.) to help other facilities? Share it here!
title: '[Device]: Add configuration for [Brand/Model]'
labels: 'device-library, enhancement'
assignees: ''
---

### 🛠️ Hardware Details
* **Manufacturer / Brand:** 
* **Model Name / Number:** 
* **Device Type:** (e.g., Digital Multimeter, Stepper Motor Controller, Pixel Detector, Function Generator)
* **Interface Protocol:** (e.g., Modbus, TCP/IP Socket, Serial RS-232, USB-TMC)

### 📂 Configuration Code / Dictionary
Please share the configuration dictionary or the structure helper you created using `epicsdev` below. 

```python
# Paste your epicsdev setup code or structural layout dictionary here
# Example:
# my_device = {
#     "voltage": {"type": "float", "mode": "r", "desc": "Output voltage"},
#     "state": {"type": "bool", "mode": "rw", "desc": "Power relay switch"}
# }
```

### 📋 Additional Context / Instructions
Add any specific manual parameters, quirks, or notes about the PVAccess server setup that would help another engineer drop this right into their control loop room.

---
*Thank you for contributing your setup! We will review this and add it directly to our `examples/` or `contrib/devices/` catalog so other research facilities can benefit from your work.*
