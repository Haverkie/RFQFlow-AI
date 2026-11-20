import uuid
from decimal import Decimal
from sqlalchemy.orm import Session
from app.database import engine, Base, SessionLocal
from app.models.organization import Organization
from app.models.user import User
from app.models.customer import Customer
from app.models.product import Product
from app.security import get_password_hash

DEMO_PRODUCTS = [
    # 1. Industrial Valves (5 items)
    {
        "sku": "VLV-SOL-52-24V",
        "name": "5/2 Way Solenoid Valve 24V DC",
        "category": "Industrial Valves",
        "description": "5/2 single solenoid directional control valve with manual override, 24V DC coil, 1/4\" BSP port size.",
        "technical_specifications": {"ways": "5/2", "voltage": "24V DC", "port_size": "1/4 BSP", "operating_pressure_bar": "1.5-8.0", "flow_rate_lpm": 950},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("2450.00"),
        "hsn_code": "84812000",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 85,
        "lead_time_days": 3
    },
    {
        "sku": "VLV-BAL-CF8M-2IN",
        "name": "2-Inch Stainless Steel Ball Valve CF8M",
        "category": "Industrial Valves",
        "description": "Three-piece full bore stainless steel SS316 ball valve with PTFE seat, Class 150 flanged connection.",
        "technical_specifications": {"size_inch": "2.0", "material": "SS316 / CF8M", "seat": "PTFE", "pressure_class": "Class 150", "end_connection": "Flanged ANSI B16.5"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("8750.00"),
        "hsn_code": "84818030",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 40,
        "lead_time_days": 5
    },
    {
        "sku": "VLV-BUT-CI-DN100",
        "name": "DN100 Cast Iron Wafer Butterfly Valve",
        "category": "Industrial Valves",
        "description": "Wafer type butterfly valve with ductile iron disc, EPDM seat, PN16 rating, lever operated.",
        "technical_specifications": {"size": "DN100 (4 inch)", "body_material": "Cast Iron GG25", "disc": "Ductile Iron", "liner": "EPDM", "rating": "PN16"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("3800.00"),
        "hsn_code": "84818030",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 60,
        "lead_time_days": 4
    },
    {
        "sku": "VLV-CHK-NRV-1IN",
        "name": "1-Inch Non-Return Dual Plate Check Valve",
        "category": "Industrial Valves",
        "description": "Forged steel dual plate non-return check valve, spring loaded, 1 inch NPT female thread.",
        "technical_specifications": {"size": "1 inch", "type": "Dual Plate Check Valve", "body": "A105 Forged Steel", "cracking_pressure_psi": "5.0"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("1650.00"),
        "hsn_code": "84813000",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 120,
        "lead_time_days": 2
    },
    {
        "sku": "VLV-PRV-DIR-12IN",
        "name": "Direct Acting Pressure Relief Valve 1/2\"",
        "category": "Industrial Valves",
        "description": "Brass body direct acting relief valve with adjustable spring 1-12 Bar, 1/2 inch BSP male/female.",
        "technical_specifications": {"size": "1/2 inch", "set_pressure_bar": "1-12 adjustable", "body": "Forged Brass", "medium": "Compressed Air / Water"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("2100.00"),
        "hsn_code": "84814000",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 45,
        "lead_time_days": 3
    },

    # 2. Pneumatic Cylinders (5 items)
    {
        "sku": "CYL-PNE-50-100-DA",
        "name": "ISO 15552 Pneumatic Cylinder 50mm Bore x 100mm Stroke",
        "category": "Pneumatic Cylinders",
        "description": "Standard ISO 15552 double-acting pneumatic cylinder, magnetic piston, adjustable end cushioning, G1/4 ports.",
        "technical_specifications": {"bore_mm": 50, "stroke_mm": 100, "action": "Double Acting", "magnetic": True, "cushioning": "Adjustable both ends", "max_pressure_bar": 10},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("3200.00"),
        "hsn_code": "84123100",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 150,
        "lead_time_days": 4
    },
    {
        "sku": "CYL-PNE-63-200-DA",
        "name": "Heavy Duty Pneumatic Cylinder 63mm Bore x 200mm Stroke",
        "category": "Pneumatic Cylinders",
        "description": "ISO 15552 tie rod heavy duty pneumatic cylinder with hard chrome plated piston rod, magnetic, G3/8 ports.",
        "technical_specifications": {"bore_mm": 63, "stroke_mm": 200, "action": "Double Acting", "magnetic": True, "rod_material": "Hard Chrome C45"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("4650.00"),
        "hsn_code": "84123100",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 75,
        "lead_time_days": 5
    },
    {
        "sku": "CYL-PNE-CMP-32-25",
        "name": "Compact Guide Pneumatic Cylinder 32mm Bore x 25mm Stroke",
        "category": "Pneumatic Cylinders",
        "description": "Space-saving compact cylinder with dual guide rods for anti-rotation, anodized aluminum alloy body.",
        "technical_specifications": {"bore_mm": 32, "stroke_mm": 25, "guide": "Dual Guide Rods", "mounting": "Direct bolt-through"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("2850.00"),
        "hsn_code": "84123100",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 90,
        "lead_time_days": 3
    },
    {
        "sku": "CYL-PNE-ROD-40-500",
        "name": "Rodless Magnetic Pneumatic Cylinder 40mm Bore x 500mm Stroke",
        "category": "Pneumatic Cylinders",
        "description": "Magnetically coupled rodless linear drive cylinder for pick-and-place automation and extended strokes.",
        "technical_specifications": {"bore_mm": 40, "stroke_mm": 500, "type": "Magnetically Coupled Rodless", "load_capacity_kg": 40},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("14200.00"),
        "hsn_code": "84123100",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "low_stock",
        "stock_quantity": 12,
        "lead_time_days": 10
    },
    {
        "sku": "CYL-PNE-ROT-50-90",
        "name": "Rotary Vane Pneumatic Actuator 50mm - 90 Degree",
        "category": "Pneumatic Cylinders",
        "description": "Quarter turn rotary pneumatic actuator, 90 degree angle rotation, double vane high torque output.",
        "technical_specifications": {"size": "50mm", "rotation_angle_deg": 90, "torque_nm": 18.5, "operating_pressure_bar": "3-7"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("6400.00"),
        "hsn_code": "84123900",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 35,
        "lead_time_days": 6
    },

    # 3. Electric Motors (5 items)
    {
        "sku": "MTR-IND-3P-5HP",
        "name": "Three-Phase Induction Motor 5HP (3.7kW) 1440 RPM",
        "category": "Electric Motors",
        "description": "Squirrel cage high efficiency IE3 TEFC three-phase induction motor, 415V, 50Hz, foot mounted B3.",
        "technical_specifications": {"power_hp": 5.0, "power_kw": 3.7, "rpm": 1440, "poles": 4, "efficiency_class": "IE3", "mounting": "Foot B3", "voltage": "415V 3-Phase"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("18500.00"),
        "hsn_code": "85015210",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 30,
        "lead_time_days": 7
    },
    {
        "sku": "MTR-IND-3P-10HP",
        "name": "Three-Phase Induction Motor 10HP (7.5kW) 1440 RPM",
        "category": "Electric Motors",
        "description": "Heavy industrial duty IE3 motor, cast iron frame 132M, IP55 enclosure, Class F insulation, flange mounted B5.",
        "technical_specifications": {"power_hp": 10.0, "power_kw": 7.5, "rpm": 1440, "frame": "132M", "mounting": "Flange B5", "efficiency": "IE3"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("31200.00"),
        "hsn_code": "85015210",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 20,
        "lead_time_days": 7
    },
    {
        "sku": "MTR-SRV-AC-1KW",
        "name": "AC Servo Motor & Drive Kit 1kW 3000 RPM 3.18Nm",
        "category": "Electric Motors",
        "description": "High dynamic response brushless AC servo motor with matched digital servo drive and 17-bit absolute encoder.",
        "technical_specifications": {"power_kw": 1.0, "rated_rpm": 3000, "rated_torque_nm": 3.18, "encoder": "17-bit Absolute", "drive_input": "1-phase / 3-phase 220V"},
        "unit_of_measurement": "SET",
        "base_selling_price": Decimal("28900.00"),
        "hsn_code": "85015290",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 25,
        "lead_time_days": 5
    },
    {
        "sku": "MTR-GRD-INL-2HP",
        "name": "In-Line Helical Geared Motor 2HP 75 RPM Output",
        "category": "Electric Motors",
        "description": "Coaxial helical gearmotor with hardened ground gears, output speed 75 RPM, 220 Nm torque output.",
        "technical_specifications": {"power_hp": 2.0, "output_rpm": 75, "gear_ratio": "1:19.2", "torque_nm": 220, "lubrication": "Synthetic Oil Lifetime"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("22400.00"),
        "hsn_code": "84834000",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 18,
        "lead_time_days": 8
    },
    {
        "sku": "MTR-FLM-PRF-3HP",
        "name": "Flameproof Ex-d Motor 3HP 1440 RPM Zone 1 Gas Group IIA/IIB",
        "category": "Electric Motors",
        "description": "Hazardous area flameproof explosion-proof motor certified for Zone 1 and 2 chemical/petrochemical environments.",
        "technical_specifications": {"power_hp": 3.0, "certification": "Ex d IIC T4 Gb", "gas_group": "IIA/IIB", "rpm": 1440, "voltage": "415V"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("38500.00"),
        "hsn_code": "85015210",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "low_stock",
        "stock_quantity": 8,
        "lead_time_days": 14
    },

    # 4. Hydraulic Components (5 items)
    {
        "sku": "HYD-CYL-WEL-80-300",
        "name": "Welded Industrial Hydraulic Cylinder 80mm Bore x 300mm Stroke",
        "category": "Hydraulic Components",
        "description": "Heavy duty 210 Bar welded body hydraulic cylinder with spherical bearing clevis mounts and polyurethane seals.",
        "technical_specifications": {"bore_mm": 80, "stroke_mm": 300, "rod_dia_mm": 45, "max_pressure_bar": 210, "mounting": "Spherical Eye Clevis"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("16800.00"),
        "hsn_code": "84122100",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 25,
        "lead_time_days": 8
    },
    {
        "sku": "HYD-VLV-DIR-D03",
        "name": "Hydraulic Directional Solenoid Valve NG6 / D03 24V DC",
        "category": "Hydraulic Components",
        "description": "Subplate mounted 4/3 closed center directional control spool valve, CETOP 3 / NG6 size, max 315 Bar.",
        "technical_specifications": {"size": "NG6 / CETOP 3", "configuration": "4/3 Closed Center", "voltage": "24V DC", "max_flow_lpm": 60, "max_pressure_bar": 315},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("7200.00"),
        "hsn_code": "84812000",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 55,
        "lead_time_days": 4
    },
    {
        "sku": "HYD-PMP-GR-25CC",
        "name": "Hydraulic External Gear Pump 25cc/rev Group 2",
        "category": "Hydraulic Components",
        "description": "High pressure aluminum body external gear pump with SAE A 2-bolt flange, clockwise rotation, 200 Bar continuous.",
        "technical_specifications": {"displacement_cc_rev": 25.0, "flange": "SAE A 2-bolt", "shaft": "1:8 Tapered", "max_continuous_bar": 200},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("9400.00"),
        "hsn_code": "84136020",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 40,
        "lead_time_days": 6
    },
    {
        "sku": "HYD-FLT-RET-100",
        "name": "Tank-Top Mounted Hydraulic Return Line Filter 10 Micron",
        "category": "Hydraulic Components",
        "description": "In-tank return line filter with visual clogging indicator, 100 LPM flow rating, microglass 10-micron element.",
        "technical_specifications": {"filtration_micron": 10, "flow_capacity_lpm": 100, "port_size": "G 1\"", "bypass_pressure_bar": 1.75},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("3800.00"),
        "hsn_code": "84212900",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 70,
        "lead_time_days": 3
    },
    {
        "sku": "HYD-ACC-BLD-10L",
        "name": "10-Litre Bladder Type Hydraulic Accumulator 330 Bar",
        "category": "Hydraulic Components",
        "description": "High pressure carbon steel hydraulic bladder accumulator with nitrogen gas pre-charge valve, CE stamped.",
        "technical_specifications": {"volume_litres": 10.0, "max_pressure_bar": 330, "bladder_material": "NBR", "fluid_port": "G 1-1/4 BSP"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("24500.00"),
        "hsn_code": "84798990",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "low_stock",
        "stock_quantity": 10,
        "lead_time_days": 12
    },

    # 5. Industrial Sensors (5 items)
    {
        "sku": "SNS-PRS-0-10BAR",
        "name": "Digital Pressure Transmitter 0-10 Bar 4-20mA Output",
        "category": "Industrial Sensors",
        "description": "Piezoresistive stainless steel 316L pressure sensor with 4-20mA two-wire output, G1/4 process connection, M12 plug.",
        "technical_specifications": {"range_bar": "0-10", "output": "4-20mA", "accuracy_fs": "0.5%", "connection": "G 1/4 Male", "electrical_conn": "M12 4-pin"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("4850.00"),
        "hsn_code": "90262000",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 110,
        "lead_time_days": 2
    },
    {
        "sku": "SNS-PRS-0-100BAR",
        "name": "High Range Pressure Transmitter 0-100 Bar 0-10V Output",
        "category": "Industrial Sensors",
        "description": "Hydraulic line pressure transmitter 0-100 Bar with 0-10V DC analog output and surge protection.",
        "technical_specifications": {"range_bar": "0-100", "output": "0-10V DC", "burst_pressure_bar": 300, "wetted_parts": "SS316L"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("5600.00"),
        "hsn_code": "90262000",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 65,
        "lead_time_days": 3
    },
    {
        "sku": "SNS-PRX-IND-M18",
        "name": "Inductive Proximity Sensor M18 PNP Normally Open",
        "category": "Industrial Sensors",
        "description": "Nickel-plated brass cylindrical proximity sensor, 8mm sensing distance, 10-30V DC, IP67 enclosure, 2m cable.",
        "technical_specifications": {"diameter": "M18", "sensing_range_mm": 8.0, "output_type": "PNP NO", "voltage": "10-30V DC", "switching_frequency_hz": 500},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("1150.00"),
        "hsn_code": "85365090",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 250,
        "lead_time_days": 1
    },
    {
        "sku": "SNS-OPT-LSR-500",
        "name": "Diffuse Laser Photoelectric Sensor 500mm Range",
        "category": "Industrial Sensors",
        "description": "Visible red laser class 1 photoelectric sensor with background suppression, teach-in pushbutton, 1ms response.",
        "technical_specifications": {"light_source": "Red Laser (650nm)", "sensing_distance_mm": "50-500", "output": "Push-pull (PNP/NPN)", "response_time_ms": 1.0},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("6800.00"),
        "hsn_code": "85365090",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 45,
        "lead_time_days": 3
    },
    {
        "sku": "SNS-TMP-RTD-PT100",
        "name": "Industrial Temperature Sensor RTD Pt100 Class A",
        "category": "Industrial Sensors",
        "description": "3-wire Pt100 RTD duplex sensor with terminal head, 6mm probe diameter x 200mm length, -50 to +400 deg C.",
        "technical_specifications": {"element": "Pt100 Class A", "wires": 3, "probe_dia_mm": 6.0, "probe_length_mm": 200, "temp_range_c": "-50 to 400"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("2250.00"),
        "hsn_code": "90251920",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 80,
        "lead_time_days": 2
    },

    # 6. Industrial Pumps (5 items)
    {
        "sku": "PMP-CNT-SS-3HP",
        "name": "Stainless Steel Horizontal Centrifugal Pump 3HP (SS316)",
        "category": "Industrial Pumps",
        "description": "End-suction mono-block centrifugal process pump, SS316 impeller and casing, mechanical seal, 25 m3/h at 22m head.",
        "technical_specifications": {"power_hp": 3.0, "flow_rate_m3h": 25.0, "head_meters": 22.0, "material": "SS316", "suction_delivery_mm": "50x40"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("34500.00"),
        "hsn_code": "84137010",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 22,
        "lead_time_days": 7
    },
    {
        "sku": "PMP-DIA-AIR-1IN",
        "name": "1-Inch Air Operated Double Diaphragm (AODD) Pump",
        "category": "Industrial Pumps",
        "description": "Polypropylene casing with PTFE Teflon diaphragms for chemical and solvent transfer, max flow 150 LPM, 8.4 Bar.",
        "technical_specifications": {"size": "1 inch", "body": "Polypropylene", "diaphragm": "PTFE / Santoprene", "max_flow_lpm": 150, "air_inlet": "3/8 BSP"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("28900.00"),
        "hsn_code": "84135090",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 30,
        "lead_time_days": 5
    },
    {
        "sku": "PMP-SUB-DW-5HP",
        "name": "Heavy Duty Submersible Dewatering Pump 5HP 3-Phase",
        "category": "Industrial Pumps",
        "description": "Cast iron industrial drainage submersible pump with high-chrome vortex impeller capable of handling solids up to 25mm.",
        "technical_specifications": {"power_hp": 5.0, "voltage": "415V 3-Phase", "solid_handling_mm": 25, "discharge_size_inch": 3, "max_head_m": 28},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("39800.00"),
        "hsn_code": "84137090",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 15,
        "lead_time_days": 6
    },
    {
        "sku": "PMP-DOSE-ELM-10L",
        "name": "Electromagnetic Chemical Dosing Metering Pump 10 LPH",
        "category": "Industrial Pumps",
        "description": "Microprocessor controlled solenoid diaphragm dosing pump with PVDF liquid end, stroke rate adjustment 0-180 pulses/min.",
        "technical_specifications": {"flow_rate_lph": 10.0, "pressure_bar": 7.0, "liquid_end": "PVDF / Ceramic Balls", "control": "Manual stroke length & digital pulse"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("14200.00"),
        "hsn_code": "84135090",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "in_stock",
        "stock_quantity": 40,
        "lead_time_days": 3
    },
    {
        "sku": "PMP-VRT-INL-75HP",
        "name": "Vertical Multistage Inline Booster Pump 7.5HP (SS304)",
        "category": "Industrial Pumps",
        "description": "High pressure vertical multistage centrifugal inline booster pump, 12 stages, delivers 10 m3/h at 120m head.",
        "technical_specifications": {"power_hp": 7.5, "stages": 12, "rated_head_m": 120, "flow_m3h": 10.0, "impellers": "SS304 fabricated"},
        "unit_of_measurement": "PCS",
        "base_selling_price": Decimal("52000.00"),
        "hsn_code": "84137010",
        "tax_rate_percent": Decimal("18.00"),
        "stock_status": "low_stock",
        "stock_quantity": 6,
        "lead_time_days": 10
    }
]


def seed_database():
    db = SessionLocal()
    try:
        # 1. Organization
        org = db.query(Organization).filter(Organization.slug == "haverkie-ai").first()
        if not org:
            org = Organization(
                name="Haverkie Industrial AI Systems Ltd.",
                slug="haverkie-ai",
                business_address="Haverkie Tech Park, Sector 18, Hinjewadi Phase 1, Pune, Maharashtra 411057",
                gstin="27AABCU9603R1ZM",
                phone="+91 20 6710 4400",
                email="contact@haverkie.ai",
                website="https://haverkie.ai",
                state="Maharashtra",
                state_code="27",
                default_quotation_terms=(
                    "1. Validity: 30 days from date of quotation issue.\n"
                    "2. Payment Terms: 30 days net from invoice date.\n"
                    "3. Taxes & Duties: GST at 18% extra as specified.\n"
                    "4. Freight & Delivery: Ex-Works warehouse, Pune. Transit insurance extra.\n"
                    "5. Warranty: 18 months from shipment or 12 months from commissioning."
                ),
                quotation_number_prefix="QT-",
                quotation_next_number=1001
            )
            db.add(org)
            db.flush()
            print(f"[Seed] Created Organization: {org.name}")

        # 2. Users (Admin and Sales User)
        admin_user = db.query(User).filter(User.email == "admin@haverkie.ai").first()
        if not admin_user:
            admin_user = User(
                organization_id=org.id,
                email="admin@haverkie.ai",
                password_hash=get_password_hash("Admin@123456"),
                full_name="Vikramaditya Rao (Admin)",
                role="admin",
                is_active=True
            )
            db.add(admin_user)
            print("[Seed] Created Admin User: admin@haverkie.ai (Password: Admin@123456)")

        sales_user = db.query(User).filter(User.email == "sales@haverkie.ai").first()
        if not sales_user:
            sales_user = User(
                organization_id=org.id,
                email="sales@haverkie.ai",
                password_hash=get_password_hash("Sales@123456"),
                full_name="Rohan Joshi (Sales Engineer)",
                role="sales_user",
                is_active=True
            )
            db.add(sales_user)
            print("[Seed] Created Sales User: sales@haverkie.ai (Password: Sales@123456)")

        # 3. Seed Customers
        customers_data = [
            {
                "company_name": "Apex Industrial Machinery Ltd.",
                "contact_person": "Rajesh Sharma",
                "email": "procurement@apexindustrial.com",
                "phone": "+91 98200 12345",
                "billing_address": "Plot 44, MIDC Bhosari Industrial Area, Pune, Maharashtra 411026",
                "shipping_address": "Works Unit 2, Chakan Industrial Phase II, Pune 410501",
                "gstin": "27AABCA1234P1Z5",
                "state": "Maharashtra",
                "state_code": "27"
            },
            {
                "company_name": "Bharat Precision Engineering Corp.",
                "contact_person": "Sunil Verma",
                "email": "purchasing@bharatprecision.in",
                "phone": "+91 79 4001 8899",
                "billing_address": "GIDC Naroda Industrial Estate, Ahmedabad, Gujarat 382330",
                "shipping_address": "GIDC Naroda Industrial Estate, Ahmedabad, Gujarat 382330",
                "gstin": "24AAACB9876Q1Z9",
                "state": "Gujarat",
                "state_code": "24"
            },
            {
                "company_name": "Titan Hydro-Pneumatics Pvt Ltd",
                "contact_person": "Ananya Iyer",
                "email": "rfq@titanhydropneumatics.com",
                "phone": "+91 80 2839 4411",
                "billing_address": "Peenya 3rd Phase Industrial Area, Bengaluru, Karnataka 560058",
                "shipping_address": "Peenya 3rd Phase Industrial Area, Bengaluru, Karnataka 560058",
                "gstin": "29AABCT5555M1ZK",
                "state": "Karnataka",
                "state_code": "29"
            }
        ]

        for c_data in customers_data:
            existing_c = db.query(Customer).filter(
                Customer.organization_id == org.id,
                Customer.email == c_data["email"]
            ).first()
            if not existing_c:
                new_c = Customer(organization_id=org.id, **c_data)
                db.add(new_c)
                print(f"[Seed] Created Customer: {c_data['company_name']}")

        # 4. Seed 30 Demo Products
        for p_data in DEMO_PRODUCTS:
            existing_p = db.query(Product).filter(
                Product.organization_id == org.id,
                Product.sku == p_data["sku"]
            ).first()
            if not existing_p:
                product = Product(
                    organization_id=org.id,
                    is_demo_data=True,
                    **p_data
                )
                db.add(product)

        db.commit()
        print(f"[Seed] Successfully verified and seeded {len(DEMO_PRODUCTS)} demo industrial products across 6 categories!")

    except Exception as e:
        db.rollback()
        print(f"[Seed] Error seeding database: {e}")
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    seed_database()
