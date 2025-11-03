SAFETY_STOCK = {
    'Plastic Front Panel - Std 1': 3000, 
    'Plastic Front Panel - Std 2': 800, 
    'Plastic Front Panel - Exec': 800, 
    'Plastic Front Panel - Primium': 500, 
    'Metal Frame': 2000, 
    'Display': 3100, 
    'PCB Assy- Std 1and 2': 6100, 
    'PCB Assy - Exec': 1200, 
    'PCB Assy - Premium': 600, 
    'Knob - Std/Exec': 4000, 
    'Knob - Premium': 400, 
    'Rubber Washer': 2000, 
    'Screw': 1800, 
    'Connector - Flex': 1800, 
    'Sticker': 1300, 
    'PCB control': 2700
}

PARTS = [
    "Plastic Front Panel - Std 1",
    "Plastic Front Panel - Std 2",
    "Plastic Front Panel - Exec",
    "Plastic Front Panel - Primium",
    "Metal Frame",
    "Display",
    "PCB Assy - Std 1and 2",
    "PCB Assy - Exec",
    "PCB Assy - Premium",
    "Knob - Std/Exec",
    "Knob - Premium",
    "Rubber Washer",
    "Screw",
    "Connector - Flex",
    "Sticker",
    "PCB control"
]

for p in PARTS:

    ss = SAFETY_STOCK.get(p, 0)
    print(ss)