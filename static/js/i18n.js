// i18n.js - Sovereign Multilingual Engine for Rajya Raksha CAD-OS
// Complete Client-Side Localized Translation Engine
// Supports: English (en), Telugu (te), Hindi (hi), Tamil (ta)

(function () {
    'use strict';

    const translations = {
        te: {
            // Header & Sovereign Identity
            'RAJYA RAKSHA': 'రాజ్య రక్ష',
            '// CAD-OS': '// CAD-OS',
            'Sovereign Dispatch Command': 'సార్వభౌమ డిస్పాచ్ కమాండ్',
            'Operational Protocol Alpha: Unified State Emergency Medical Telemetry Active': 'ఆపరేషనల్ ప్రోటోకాల్ ఆల్ఫా: ఏకీకృత రాష్ట్ర అత్యవసర వైద్య టెలిమెట్రీ సక్రియంగా ఉంది',
            'DEFCON 2 DISPATCH READINESS': 'డెఫ్‌కాన్ 2 డిస్పాచ్ సంసిద్ధత',
            'SYS-TIME: UTC+05:30': 'సిస్టమ్ సమయం: UTC+05:30',
            'GRID: OPTIMAL': 'గ్రిడ్: ఆప్టిమల్',
            'Encrypted State Mesh Active': 'ఎన్‌క్రిప్టెడ్ స్టేట్ మెష్ సక్రియంగా ఉంది',
            'VER 4.8.2-SECURE': 'VER 4.8.2-సురక్షితం',
            'All rights reserved.': 'సర్వ హక్కులు ప్రత్యేకించబడ్డాయి.',
            'Sovereign Emergency Response & Intelligent Autonomous Dispatch Platform. Ministry of Health & State Emergency Infrastructure.': 'సార్వభౌమ అత్యవసర స్పందన & సమగ్ర డిస్పాచ్ ప్లాట్‌ఫారమ్. ఆరోగ్య మంత్రిత్వ శాఖ & రాష్ట్ర అత్యవసర విభాగం.',

            // Navigation Links
            'Command Gateway': 'కమాండ్ గేట్‌వే',
            'Dispatcher Console': 'డిస్పాచర్ కన్సోల్',
            'Citizen Requester': 'పౌర అభ్యర్థన పోర్టల్',
            'Driver HUD': 'డ్రైవర్ HUD',
            'Provider Fleet': 'వాహన సముదాయం',
            'Analytics & Audit': 'విశ్లేషణలు & ఆడిట్',
            'Integrations': 'సిస్టమ్ అనుసంధానాలు',
            'Audit Logs': 'ఆడిట్ లాగ్‌లు',
            'Sign Out': 'లాగ్ అవుట్',
            'English (EN)': 'ఇంగ్లీష్ (EN)',
            'Hindi (HI)': 'హిందీ (HI)',
            'Tamil (TA)': 'తమిళం (TA)',
            'Telugu (TE)': 'తెలుగు (TE)',

            // Authentication & Gateway
            'Emergency Operations Login': 'అత్యవసర కార్యకలాపాల లాగిన్',
            'Sign In to Platform': 'ప్లాట్‌ఫారమ్‌కు లాగిన్ అవ్వండి',
            'Create an Account': 'కొత్త ఖాతాను సృష్టించండి',
            'Already have an account? Sign in': 'ఇప్పటికే ఖాతా ఉందా? లాగిన్ అవ్వండి',
            'Don\'t have an account? Register': 'ఖాతా లేదా? ఇక్కడ నమోదు చేసుకోండి',
            'Email Address': 'ఈమెయిల్ చిరునామా',
            'Password': 'పాస్‌వర్డ్',
            'Confirm Password': 'పాస్‌వర్డ్‌ను నిర్ధారించండి',
            'Full Name': 'పూర్తి పేరు',
            'Phone Number': 'ఫోన్ నంబర్',
            'Select Your Role': 'మీ పాత్రను ఎంచుకోండి',
            'Remember Me': 'నన్ను గుర్తుంచుకో',
            'Sign In': 'లాగిన్ అవ్వండి',
            'Register': 'నమోదు చేసుకోండి',
            'Quick Access Credentials': 'శీఘ్ర ప్రాప్యత ఆధారాలు',
            'Citizen': 'పౌరుడు',
            'Dispatcher': 'డిస్పాచర్',
            'Provider': 'వాహన ప్రదాత',
            'Driver': 'డ్రైవర్',
            'Admin': 'నిర్వాహకుడు',
            'Subsystems': 'ఉపవ్యవస్థలు',
            'Active Units': 'క్రియాశీల యూనిట్లు',
            'Average Response Time': 'సగటు ప్రతిస్పందన సమయం',
            'Statewide Network Nodes': 'రాష్ట్రవ్యాప్త నెట్‌వర్క్ నోడ్‌లు',
            'Live System Telemetry': 'ప్రత్యక్ష సిస్టమ్ టెలిమెట్రీ',
            'Critical MICU on Standby': 'స్టాండ్‌బైలో ఉన్న MICU అత్యవసర వాహనాలు',
            'Urban Patrol Units': 'పట్టణ పెట్రోలింగ్ యూనిట్లు',
            'Rapid ALS Responders': 'రాపిడ్ ALS అత్యవసర స్పందనదారులు',
            'Autonomous Dispatch Routing Active': 'స్వయంప్రతిపత్తి డిస్పాచ్ రూటింగ్ సక్రియం',
            'National Emergency Transit System': 'జాతీయ అత్యవసర రవాణా వ్యవస్థ',
            'Unified State CAD-OS Subsystems': 'ఏకీకృత రాష్ట్ర CAD-OS ఉపవ్యవస్థలు',

            // Citizen Requester & SOS
            'Emergency Transportation': 'అత్యవసర రవాణా సేవలు',
            'REQUEST EMERGENCY AMBULANCE': 'అత్యవసర అంబులెన్స్ అభ్యర్థించండి',
            'Instant SOS Dispatch': 'తక్షణ SOS డిస్పాచ్',
            'One-Touch Emergency Presets': 'ఒక-టచ్ అత్యవసర ఎంపికలు',
            'Cardiac Arrest': 'గుండెపోటు (కార్డియాక్ అరెస్ట్)',
            'Road Trauma': 'రోడ్డు ప్రమాదం (ట్రామా)',
            'Severe Stroke': 'తీవ్రమైన పక్షవాతం (స్ట్రోక్)',
            'Respiratory Failure': 'శ్వాసకోశ వైఫల్యం',
            'Critical cardiac distress / CPR required': 'తీవ్ర గుండె సమస్య / CPR అవసరం',
            'High-velocity collision / heavy hemorrhage': 'తీవ్రమైన ప్రమాదం / అధిక రక్తస్రావం',
            'Sudden facial drooping, speech difficulty': 'ముఖం వంకరపోవడం, మాట్లాడటం కష్టం',
            'Acute asthma / oxygen saturation drop': 'తీవ్రమైన ఆస్తమా / ఆక్సిజన్ క్షీణత',
            'Request Emergency Transportation': 'అత్యవసర రవాణాను అభ్యర్థించండి',
            'Emergency Category': 'అత్యవసర వర్గం',
            'Select Category': 'వర్గాన్ని ఎంచుకోండి',
            'Description': 'వివరాలు',
            'Describe emergency situation and condition...': 'అత్యవసర పరిస్థితిని వివరించండి...',
            'Pickup Location': 'పికప్ లొకేషన్',
            'Destination Location': 'గమ్యస్థాన స్థానం',
            'Use My Current Location': 'నా ప్రస్తుత స్థానాన్ని ఉపయోగించండి',
            'Click on map to select pickup location': 'పికప్ స్థానాన్ని ఎంచుకోవడానికి మ్యాప్‌పై క్లిక్ చేయండి',
            'Patient or Caller Information': 'రోగి లేదా కాలర్ సమాచారం',
            'Patient Name': 'రోగి పేరు',
            'Patient Age': 'రోగి వయస్సు',
            'Patient Gender': 'రోగి లింగం',
            'Male': 'పురుషుడు',
            'Female': 'స్త్రీ',
            'Other': 'ఇతర',
            'Submit Emergency Request': 'అత్యవసర అభ్యర్థనను సమర్పించండి',
            'Cancel Request': 'అభ్యర్థనను రద్దు చేయండి',
            'Live Tracking': 'ప్రత్యక్ష ట్రాకింగ్',
            '12-Stage Visual Lifecycle & Biosensor Dossier': '12-దశల విజువల్ లైఫ్‌సైకిల్ & బయోసెన్సార్ డోసియర్',
            'Assigned Vehicle': 'కేటాయించిన వాహనం',
            'Assigned Driver': 'కేటాయించిన డ్రైవర్',
            'Estimated Arrival Time': 'చేరే అంచనా సమయం (ETA)',
            'Distance': 'దూరం',
            'Vehicle Type': 'వాహనం రకం',
            'Registration Number': 'రిజిస్ట్రేషన్ నంబర్',
            'Driver Contact': 'డ్రైవర్ ఫోన్ నంబర్',
            'Track On Map': 'మ్యాప్‌లో ట్రాక్ చేయండి',
            'ABHA Health ID': 'ABHA హెల్త్ ఐడి',
            'Heart Rate': 'గుండె స్పందన రేటు',
            'Blood Pressure': 'రక్తపోటు (BP)',
            'SpO2 Saturation': 'ఆక్సిజన్ లెవెల్ (SpO2)',
            'Live Biosensors Stream': 'ప్రత్యక్ష బయోసెన్సార్ల ప్రసారం',
            'Emergency Request History': 'అత్యవసర అభ్యర్థనల చరిత్ర',
            'No previous emergency requests found.': 'గత అత్యవసర అభ్యర్థనలు ఏవీ లేవు.',
            'Status': 'స్థితి',
            'Created': 'సృష్టించబడింది',
            'Completed': 'పూర్తయింది',
            'Cancelled': 'రద్దు చేయబడింది',

            // Dispatcher Console
            'Central Emergency Dispatch Console': 'కేంద్ర అత్యవసర డిస్పాచ్ కన్సోల్',
            'Active Emergencies': 'క్రియాశీల అత్యవసరాలు',
            'Available Vehicles': 'అందుబాటులో ఉన్న వాహనాలు',
            'Hospital Capacity': 'ఆసుపత్రి పడకల సామర్థ్యం',
            'Receiving Hospital Bed Diversion Status': 'చేర్చుకునే ఆసుపత్రుల పడకల సంసిద్ధత',
            'Dispatch Recommendations': 'డిస్పాచ్ సిఫార్సులు',
            'MCDA Score': 'MCDA స్కోరు',
            'Instant Dispatch': 'వెంటనే డిస్పాచ్ చేయండి',
            'Override Allocation': 'కేటాయింపును భర్తీ చేయండి',
            'Live Dispatch Radar': 'ప్రత్యక్ష డిస్పాచ్ రాడార్',
            'Pending Emergencies Queue': 'పెండింగ్ అత్యవసరాల వరుస',
            'Priority': 'ప్రాధాన్యత',
            'Category': 'వర్గం',
            'Location': 'స్థానం',
            'Elapsed Time': 'గడిచిన సమయం',
            'Actions': 'చర్యలు',
            'Triage Level': 'ట్రియాజ్ స్థాయి',
            'CRITICAL': 'తీవ్రమైనది (క్రిటికల్)',
            'HIGH': 'అధికం',
            'MEDIUM': 'మధ్యస్థం',
            'LOW': 'తక్కువ',
            'SUBMITTED': 'సమర్పించబడింది',
            'UNDER_REVIEW': 'సమీక్షలో ఉంది',
            'SEARCHING_VEHICLES': 'వాహనాల కోసం శోధిస్తోంది',
            'VEHICLE_ASSIGNED': 'వాహనం కేటాయించబడింది',
            'DRIVER_ACCEPTED': 'డ్రైవర్ ఆమోదించారు',
            'EN_ROUTE_TO_PICKUP': 'పికప్ స్థలానికి బయలుదేరింది',
            'ARRIVED_AT_PICKUP': 'పికప్ వద్దకు చేరుకుంది',
            'PATIENT_ONBOARD': 'రోగి వాహనంలో ఉన్నారు',
            'EN_ROUTE_TO_DESTINATION': 'ఆసుపత్రికి బయలుదేరింది',
            'UNFULFILLED': 'నెరవేరలేదు',
            'Clinical Override Justification': 'వైద్య పరమైన ముందస్తు నిర్ణయం',
            'Select Override Reason': 'కారణాన్ని ఎంచుకోండి',
            'Override & Force Dispatch': 'ముందస్తు నిర్ణయంతో డిస్పాచ్ చేయండి',
            'Cancel Override': 'రద్దు చేయండి',
            'Distance to Scene': 'సంఘటన స్థలానికి దూరం',
            'Travel Time': 'ప్రయాణ సమయం',
            'Capability Match': 'సామర్థ్య సరిపోలిక',
            'Coverage Score': 'కవరేజ్ స్కోరు',
            'Availability': 'లభ్యత',

            // Driver HUD
            'Driver & Paramedic Console': 'డ్రైవర్ & పారామెడిక్ కన్సోల్',
            'On Duty': 'డ్యూటీలో ఉన్నారు',
            'Off Duty': 'డ్యూటీలో లేరు',
            'Duty Status': 'డ్యూటీ స్థితి',
            'Vehicle Telemetry': 'వాహన టెలిమెట్రీ',
            'Active Emergency Mission': 'క్రియాశీల అత్యవసర మిషన్',
            'No Active Mission Assigned': 'ఎలాంటి యాక్టివ్ మిషన్ కేటాయించబడలేదు',
            'Trip Progression': 'ట్రిప్ పురోగతి',
            '1. Acknowledged': '1. గుర్తించారు',
            '2. Dispatched': '2. డిస్పాచ్ అయ్యింది',
            '3. En Route Scene': '3. ఘటనా స్థలానికి బయలుదేరారు',
            '4. Arrive Scene': '4. ఘటనా స్థలానికి చేరుకున్నారు',
            '5. Patient Onboard': '5. రోగి వాహనంలోకి ఎక్కారు',
            '6. Transit ED': '6. ఎమర్జెన్సీ వార్డుకు బయలుదేరారు',
            '7. Handoff Complete': '7. రోగిని అప్పగించారు',
            'Report Breakdown': 'వాహన సమస్యను నివేదించండి',
            'Vehicle Breakdown or Inoperative': 'వాహనం పనిచేయకపోవడం లేదా బ్రేక్‌డౌన్',
            'Green Wave Corridor Active': 'గ్రీన్ వేవ్ కారిడార్ సక్రియంగా ఉంది',
            'Emergency Signals Synchronized': 'అత్యవసర ట్రాఫిక్ సిగ్నల్స్ అనుసంధానించబడ్డాయి',
            'Turn-by-turn Tactical Navigation': 'టర్న్-బై-టర్న్ నావిగేషన్',
            'Destination Hospital': 'చేరాల్సిన ఆసుపత్రి',
            'Patient Bedside Telemetry': 'రోగి పడక పక్కన టెలిమెట్రీ',
            'Broadcast GPS Beacon': 'GPS లొకేషన్‌ను ప్రసారం చేయండి',
            'GPS Beacon Transmitting Live': 'ప్రత్యక్షంగా GPS ప్రసారం అవుతోంది',

            // Provider Fleet
            'Registered Fleet': 'నమోదిత వాహన శ్రేణి',
            'Employed Drivers': 'నియమించబడిన డ్రైవర్లు',
            'Fleet Readiness': 'వాహనాల సంసిద్ధత',
            'Add Emergency Vehicle': 'అత్యవసర వాహనాన్ని జోడించండి',
            'Register Vehicle': 'వాహనాన్ని నమోదు చేయండి',
            'Vehicle Registration Number': 'వాహనం రిజిస్ట్రేషన్ నంబర్',
            'Base Station': 'బేస్ స్టేషన్',
            'Capacity': 'సామర్థ్యం',
            'Operational Status': 'ఆపరేషనల్ స్థితి',
            'AVAILABLE': 'అందుబాటులో ఉంది',
            'BUSY': 'బిజీగా ఉంది',
            'MAINTENANCE': 'మరమ్మత్తులో ఉంది',
            'OFFLINE': 'ఆఫ్‌లైన్',
            'Narcotics Vault': 'నార్కోటిక్స్ వాల్ట్',
            'CDSCO Biometric Lock': 'CDSCO బయోమెట్రిక్ లాక్',
            'Controlled Substances Audit': 'నియంత్రిత ఔషధాల ఆడిట్',
            'Save Vehicle': 'వాహనాన్ని సేవ్ చేయండి',
            'Close': 'మూసివేయండి',

            // Analytics & Audit
            'Operational Analytics': 'ఆపరేషనల్ విశ్లేషణలు',
            'Audit Trail Logs': 'ఆడిట్ ట్రయల్ లాగ్‌లు',
            'Integration Status': 'ఇంటిగ్రేషన్ స్థితి',
            'Response Velocity': 'ప్రతిస్పందన వేగం',
            'Target Compliance Rate': 'లక్ష్య సాధన రేటు',
            'Total Emergencies Serviced': 'మొత్తం సేవలందించిన అత్యవసరాలు',
            'Fleet Utilization Rate': 'వాహనాల వినియోగ రేటు',
            'Emergency Priority Distribution': 'అత్యవసర ప్రాధాన్యతల పంపిణీ',
            'Emergency Category Distribution': 'అత్యవసర వర్గాల పంపిణీ',
            'Fleet Status Overview': 'వాహనాల స్థితి సమీక్ష',
            'Cryptographic Merkle Root Verification': 'క్రిప్టోగ్రాఫిక్ మెర్కిల్ రూట్ ధృవీకరణ',
            'Immutable Audit Trail': 'మార్చలేని ఆడిట్ ట్రయల్',
            'Audit Hash Verified': 'ఆడిట్ హాష్ ధృవీకరించబడింది',
            'Timestamp': 'సమయం',
            'Action': 'చర్య',
            'Actor': 'వ్యక్తి / వినియోగదారుడు',
            'Resource': 'వనరు',
            'Details': 'వివరాలు',
            'IP Address': 'IP చిరునామా'
        },
        hi: {
            // Header & Sovereign Identity
            'RAJYA RAKSHA': 'राज्य रक्षा',
            '// CAD-OS': '// CAD-OS',
            'Sovereign Dispatch Command': 'सार्वभौम प्रेषण कमान',
            'Operational Protocol Alpha: Unified State Emergency Medical Telemetry Active': 'ऑपरेशनल प्रोटोकॉल अल्फा: एकीकृत राज्य आपातकालीन चिकित्सा टेलीमेट्री सक्रिय',
            'DEFCON 2 DISPATCH READINESS': 'डेफकॉन 2 प्रेषण तत्परता',
            'SYS-TIME: UTC+05:30': 'सिस्टम समय: UTC+05:30',
            'GRID: OPTIMAL': 'ग्रिड: इष्टतम',
            'Encrypted State Mesh Active': 'एन्क्रिप्टेड स्टेट मेश सक्रिय',
            'VER 4.8.2-SECURE': 'VER 4.8.2-सुरक्षित',
            'All rights reserved.': 'सर्वाधिकार सुरक्षित।',
            'Sovereign Emergency Response & Intelligent Autonomous Dispatch Platform. Ministry of Health & State Emergency Infrastructure.': 'सार्वभौम आपातकालीन प्रतिक्रिया एवं एकीकृत प्रेषण प्लेटफॉर्म। स्वास्थ्य मंत्रालय एवं राज्य आपातकालीन बुनियादी ढांचा।',

            // Navigation Links
            'Command Gateway': 'कमांड गेटवे',
            'Dispatcher Console': 'डिस्पैचर कंसोल',
            'Citizen Requester': 'नागरिक अनुरोध पोर्टल',
            'Driver HUD': 'ड्राइवर HUD',
            'Provider Fleet': 'प्रदाता फ्लीट',
            'Analytics & Audit': 'एनालिटिक्स एवं ऑडिट',
            'Integrations': 'सिस्टम एकीकरण',
            'Audit Logs': 'ऑडिट लॉग्स',
            'Sign Out': 'साइन आउट',
            'English (EN)': 'अंग्रेजी (EN)',
            'Hindi (HI)': 'हिन्दी (HI)',
            'Tamil (TA)': 'तमिल (TA)',
            'Telugu (TE)': 'तेलुगु (TE)',

            // Authentication & Gateway
            'Emergency Operations Login': 'आपातकालीन संचालन लॉगिन',
            'Sign In to Platform': 'प्लेटफ़ॉर्म में साइन इन करें',
            'Create an Account': 'नया खाता बनाएं',
            'Already have an account? Sign in': 'पहले से खाता है? साइन इन करें',
            'Don\'t have an account? Register': 'खाता नहीं है? पंजीकरण करें',
            'Email Address': 'ईमेल पता',
            'Password': 'पासवर्ड',
            'Confirm Password': 'पासवर्ड की पुष्टि करें',
            'Full Name': 'पूरा नाम',
            'Phone Number': 'फोन नंबर',
            'Select Your Role': 'अपनी भूमिका चुनें',
            'Remember Me': 'मुझे याद रखें',
            'Sign In': 'साइन इन करें',
            'Register': 'पंजीकरण करें',
            'Quick Access Credentials': 'त्वरित पहुँच क्रेडेंशियल',
            'Citizen': 'नागरिक',
            'Dispatcher': 'डिस्पैचर',
            'Provider': 'फ्लीट प्रदाता',
            'Driver': 'ड्राइवर',
            'Admin': 'प्रशासक',
            'Subsystems': 'उप-प्रणालियाँ',
            'Active Units': 'सक्रिय इकाइयां',
            'Average Response Time': 'औसत प्रतिक्रिया समय',
            'Statewide Network Nodes': 'राज्यव्यापी नेटवर्क नोड्स',
            'Live System Telemetry': 'लाइव सिस्टम टेलीमेट्री',
            'Critical MICU on Standby': 'स्टैंडबाय पर क्रिटिकल MICU',
            'Urban Patrol Units': 'शहरी गश्ती इकाइयाँ',
            'Rapid ALS Responders': 'रैपिड ALS प्रतिक्रियाकर्ता',
            'Autonomous Dispatch Routing Active': 'स्वायत्त प्रेषण रूटिंग सक्रिय',
            'National Emergency Transit System': 'राष्ट्रीय आपातकालीन पारगमन प्रणाली',
            'Unified State CAD-OS Subsystems': 'एकीकृत राज्य CAD-OS उप-प्रणालियाँ',

            // Citizen Requester & SOS
            'Emergency Transportation': 'आपातकालीन परिवहन सेवाएं',
            'REQUEST EMERGENCY AMBULANCE': 'आपातकालीन एम्बुलेंस का अनुरोध करें',
            'Instant SOS Dispatch': 'त्वरित एसओएस प्रेषण',
            'One-Touch Emergency Presets': 'वन-टच आपातकालीन प्रीसेट',
            'Cardiac Arrest': 'हृदय गति रुकना (कार्डियक अरेस्ट)',
            'Road Trauma': 'सड़क दुर्घटना (ट्रॉमा)',
            'Severe Stroke': 'गंभीर स्ट्रोक (लकवा)',
            'Respiratory Failure': 'श्वसन विफलता',
            'Critical cardiac distress / CPR required': 'गंभीर हृदय संकट / सीपीआर की आवश्यकता',
            'High-velocity collision / heavy hemorrhage': 'तीव्र गति दुर्घटना / अत्यधिक रक्तस्राव',
            'Sudden facial drooping, speech difficulty': 'चेहरे का लटकना, बोलने में कठिनाई',
            'Acute asthma / oxygen saturation drop': 'तीव्र अस्थमा / ऑक्सीजन का स्तर गिरना',
            'Request Emergency Transportation': 'आपातकालीन परिवहन का अनुरोध करें',
            'Emergency Category': 'आपातकालीन श्रेणी',
            'Select Category': 'श्रेणी चुनें',
            'Description': 'विवरण',
            'Describe emergency situation and condition...': 'आपातकालीन स्थिति और स्थिति का वर्णन करें...',
            'Pickup Location': 'पिकअप स्थान',
            'Destination Location': 'गंतव्य स्थान',
            'Use My Current Location': 'मेरे वर्तमान स्थान का उपयोग करें',
            'Click on map to select pickup location': 'पिकअप स्थान चुनने के लिए मानचित्र पर क्लिक करें',
            'Patient or Caller Information': 'रोगी या कॉलर की जानकारी',
            'Patient Name': 'रोगी का नाम',
            'Patient Age': 'रोगी की आयु',
            'Patient Gender': 'रोगी का लिंग',
            'Male': 'पुरुष',
            'Female': 'महिला',
            'Other': 'अन्य',
            'Submit Emergency Request': 'आपातकालीन अनुरोध सबमिट करें',
            'Cancel Request': 'अनुरोध रद्द करें',
            'Live Tracking': 'लाइव ट्रैकिंग',
            '12-Stage Visual Lifecycle & Biosensor Dossier': '12-चरणीय विज़ुअल लाइफसाइकिल एवं बायोसेंसर डोजियर',
            'Assigned Vehicle': 'आवंटित वाहन',
            'Assigned Driver': 'आवंटित ड्राइवर',
            'Estimated Arrival Time': 'अनुमानित आगमन समय (ETA)',
            'Distance': 'दूरी',
            'Vehicle Type': 'वाहन का प्रकार',
            'Registration Number': 'पंजीकरण संख्या',
            'Driver Contact': 'ड्राइवर संपर्क नंबर',
            'Track On Map': 'मानचित्र पर ट्रैक करें',
            'ABHA Health ID': 'आभा स्वास्थ्य पहचान पत्र (ABHA ID)',
            'Heart Rate': 'हृदय गति',
            'Blood Pressure': 'रक्तचाप (BP)',
            'SpO2 Saturation': 'ऑक्सीजन संतृप्ति (SpO2)',
            'Live Biosensors Stream': 'लाइव बायोसेंसर स्ट्रीम',
            'Emergency Request History': 'आपातकालीन अनुरोध इतिहास',
            'No previous emergency requests found.': 'कोई पिछला आपातकालीन अनुरोध नहीं मिला।',
            'Status': 'स्थिति',
            'Created': 'निर्मित',
            'Completed': 'पूर्ण हुआ',
            'Cancelled': 'रद्द हुआ',

            // Dispatcher Console
            'Central Emergency Dispatch Console': 'केंद्रीय आपातकालीन प्रेषण कंसोल',
            'Active Emergencies': 'सक्रिय आपात स्थिति',
            'Available Vehicles': 'उपलब्ध वाहन',
            'Hospital Capacity': 'अस्पताल क्षमता',
            'Receiving Hospital Bed Diversion Status': 'प्राप्तकर्ता अस्पताल बिस्तर स्थिति',
            'Dispatch Recommendations': 'प्रेषण सिफारिशें',
            'MCDA Score': 'MCDA स्कोर',
            'Instant Dispatch': 'त्वरित प्रेषण',
            'Override Allocation': 'आवंटन ओवरराइड करें',
            'Live Dispatch Radar': 'लाइव प्रेषण रडार',
            'Pending Emergencies Queue': 'लंबित आपातकालीन कतार',
            'Priority': 'प्राथमिकता',
            'Category': 'श्रेणी',
            'Location': 'स्थान',
            'Elapsed Time': 'बीता हुआ समय',
            'Actions': 'कार्रवाई',
            'Triage Level': 'ट्राइएज स्तर',
            'CRITICAL': 'गंभीर (क्रिटिकल)',
            'HIGH': 'उच्च',
            'MEDIUM': 'मध्यम',
            'LOW': 'निम्न',
            'SUBMITTED': 'प्रस्तुत किया गया',
            'UNDER_REVIEW': 'समीक्षाधीन',
            'SEARCHING_VEHICLES': 'वाहनों की खोज जारी',
            'VEHICLE_ASSIGNED': 'वाहन आवंटित हुआ',
            'DRIVER_ACCEPTED': 'ड्राइवर ने स्वीकार किया',
            'EN_ROUTE_TO_PICKUP': 'पिकअप के लिए रवाना',
            'ARRIVED_AT_PICKUP': 'पिकअप पर पहुंचा',
            'PATIENT_ONBOARD': 'रोगी वाहन में सवार',
            'EN_ROUTE_TO_DESTINATION': 'अस्पताल के लिए रवाना',
            'UNFULFILLED': 'अपूर्ण',
            'Clinical Override Justification': 'चिकित्सीय ओवरराइड औचित्य',
            'Select Override Reason': 'कारण चुनें',
            'Override & Force Dispatch': 'ओवरराइड करें एवं जबरन प्रेषित करें',
            'Cancel Override': 'रद्द करें',
            'Distance to Scene': 'घटनास्थल तक की दूरी',
            'Travel Time': 'यात्रा समय',
            'Capability Match': 'क्षमता मिलान',
            'Coverage Score': 'कवरेज स्कोर',
            'Availability': 'उपलब्धता',

            // Driver HUD
            'Driver & Paramedic Console': 'ड्राइवर एवं पैरामेडिक कंसोल',
            'On Duty': 'ड्यूटी पर',
            'Off Duty': 'ड्यूटी से बाहर',
            'Duty Status': 'ड्यूटी स्थिति',
            'Vehicle Telemetry': 'वाहन टेलीमेट्री',
            'Active Emergency Mission': 'सक्रिय आपातकालीन मिशन',
            'No Active Mission Assigned': 'कोई सक्रिय मिशन आवंटित नहीं',
            'Trip Progression': 'यात्रा प्रगति',
            '1. Acknowledged': '1. स्वीकार किया',
            '2. Dispatched': '2. प्रेषित किया',
            '3. En Route Scene': '3. घटनास्थल के लिए रवाना',
            '4. Arrive Scene': '4. घटनास्थल पर पहुंचे',
            '5. Patient Onboard': '5. मरीज सवार हुआ',
            '6. Transit ED': '6. आपातकालीन वार्ड के लिए रवाना',
            '7. Handoff Complete': '7. मरीज सौंपा गया',
            'Report Breakdown': 'खराबी की रिपोर्ट करें',
            'Vehicle Breakdown or Inoperative': 'वाहन खराब या निष्क्रिय',
            'Green Wave Corridor Active': 'ग्रीन वेव कॉरिडोर सक्रिय',
            'Emergency Signals Synchronized': 'आपातकालीन सिग्नल समन्वयित',
            'Turn-by-turn Tactical Navigation': 'टर्न-बाय-टर्न नेविगेशन',
            'Destination Hospital': 'गंतव्य अस्पताल',
            'Patient Bedside Telemetry': 'रोगी बेडसाइड टेलीमेट्री',
            'Broadcast GPS Beacon': 'जीपीएस स्थान प्रसारित करें',
            'GPS Beacon Transmitting Live': 'जीपीएस लाइव प्रसारित हो रहा है',

            // Provider Fleet
            'Registered Fleet': 'पंजीकृत फ्लीट',
            'Employed Drivers': 'कार्यरत ड्राइवर',
            'Fleet Readiness': 'फ्लीट तत्परता',
            'Add Emergency Vehicle': 'आपातकालीन वाहन जोड़ें',
            'Register Vehicle': 'वाहन पंजीकृत करें',
            'Vehicle Registration Number': 'वाहन पंजीकरण संख्या',
            'Base Station': 'बेस स्टेशन',
            'Capacity': 'क्षमता',
            'Operational Status': 'परिचालन स्थिति',
            'AVAILABLE': 'उपलब्ध',
            'BUSY': 'व्यस्त',
            'MAINTENANCE': 'रखरखाव में',
            'OFFLINE': 'ऑफ़लाइन',
            'Narcotics Vault': 'नारकोटिक्स वॉल्ट',
            'CDSCO Biometric Lock': 'CDSCO बायोमेट्रिक लॉक',
            'Controlled Substances Audit': 'नियंत्रित पदार्थ ऑडिट',
            'Save Vehicle': 'वाहन सहेजें',
            'Close': 'बंद करें',

            // Analytics & Audit
            'Operational Analytics': 'परिचालन विश्लेषण',
            'Audit Trail Logs': 'ऑडिट ट्रेल लॉग्स',
            'Integration Status': 'एकीकरण स्थिति',
            'Response Velocity': 'प्रतिक्रिया वेग',
            'Target Compliance Rate': 'लक्ष्य अनुपालन दर',
            'Total Emergencies Serviced': 'कुल सेवित आपात स्थिति',
            'Fleet Utilization Rate': 'फ्लीट उपयोग दर',
            'Emergency Priority Distribution': 'आपातकालीन प्राथमिकता वितरण',
            'Emergency Category Distribution': 'आपातकालीन श्रेणी वितरण',
            'Fleet Status Overview': 'फ्लीट स्थिति अवलोकन',
            'Cryptographic Merkle Root Verification': 'क्रिप्टोग्राफ़िक मर्कल रूट सत्यापन',
            'Immutable Audit Trail': 'अपरिवर्तनीय ऑडिट ट्रेल',
            'Audit Hash Verified': 'ऑडिट हैश सत्यापित',
            'Timestamp': 'समय टिकट',
            'Action': 'कार्रवाई',
            'Actor': 'उपयोगकर्ता',
            'Resource': 'संसाधन',
            'Details': 'विवरण',
            'IP Address': 'आईपी पता'
        },
        ta: {
            // Header & Sovereign Identity
            'RAJYA RAKSHA': 'ராஜ்ய ரக்ஷா',
            '// CAD-OS': '// CAD-OS',
            'Sovereign Dispatch Command': 'இறையாண்மை அனுப்பும் கட்டளை',
            'Operational Protocol Alpha: Unified State Emergency Medical Telemetry Active': 'செயல்பாட்டு நெறிமுறை ஆல்பா: ஒருங்கிணைந்த மாநில அவசர மருத்துவ டெலிமெட்ரி இயங்குகிறது',
            'DEFCON 2 DISPATCH READINESS': 'டெஃப்கான் 2 அனுப்புதல் தயார்நிலை',
            'SYS-TIME: UTC+05:30': 'அமைப்பு நேரம்: UTC+05:30',
            'GRID: OPTIMAL': 'கிரிட்: சிறந்தது',
            'Encrypted State Mesh Active': 'குறியாக்கம் செய்யப்பட்ட மாநில நெட்வொர்க் இயங்குகிறது',
            'VER 4.8.2-SECURE': 'VER 4.8.2-பாதுகாப்பானது',
            'All rights reserved.': 'அனைத்து உரிமைகளும் பாதுகாக்கப்பட்டவை.',
            'Sovereign Emergency Response & Intelligent Autonomous Dispatch Platform. Ministry of Health & State Emergency Infrastructure.': 'இறையாண்மை அவசர சிகிச்சை பதில் & அனுப்பும் தளம். சுகாதார அமைச்சகம் மற்றும் மாநில அவசர கட்டமைப்பு.',

            // Navigation Links
            'Command Gateway': 'கட்டளை நுழைவாயில்',
            'Dispatcher Console': 'அனுப்புநர் பணியகம்',
            'Citizen Requester': 'குடிமக்கள் கோரிக்கை போர்டல்',
            'Driver HUD': 'டிரைவர் HUD',
            'Provider Fleet': 'வாகனக் குழு',
            'Analytics & Audit': 'பகுப்பாய்வு & தணிக்கை',
            'Integrations': 'அமைப்பு இணைப்புகள்',
            'Audit Logs': 'தணிக்கை பதிவுகள்',
            'Sign Out': 'வெளியேறு',
            'English (EN)': 'ஆங்கிலம் (EN)',
            'Hindi (HI)': 'இந்தி (HI)',
            'Tamil (TA)': 'தமிழ் (TA)',
            'Telugu (TE)': 'தெலுங்கு (TE)',

            // Authentication & Gateway
            'Emergency Operations Login': 'அவசர செயல்பாடுகள் உள்நுழைவு',
            'Sign In to Platform': 'தளத்தில் உள்நுழையவும்',
            'Create an Account': 'புதிய கணக்கை உருவாக்கவும்',
            'Already have an account? Sign in': 'ஏற்கனவே கணக்கு உள்ளதா? உள்நுழையவும்',
            'Don\'t have an account? Register': 'கணக்கு இல்லையா? பதிவு செய்யவும்',
            'Email Address': 'மின்னஞ்சல் முகவரி',
            'Password': 'கடவுச்சொல்',
            'Confirm Password': 'கடவுச்சொல்லை உறுதிப்படுத்தவும்',
            'Full Name': 'முழு பெயர்',
            'Phone Number': 'தொலைபேசி எண்',
            'Select Your Role': 'உங்கள் பங்கைத் தேர்ந்தெடுக்கவும்',
            'Remember Me': 'என்னை நினைவில் கொள்',
            'Sign In': 'உள்நுழையவும்',
            'Register': 'பதிவு செய்யவும்',
            'Quick Access Credentials': 'விரைவு அணுகல் நற்சான்றுகள்',
            'Citizen': 'குடிமகன்',
            'Dispatcher': 'அனுப்புநர்',
            'Provider': 'வாகன வழங்குநர்',
            'Driver': 'டிரைவர்',
            'Admin': 'நிர்வாகி',
            'Subsystems': 'துணை அமைப்புகள்',
            'Active Units': 'செயலில் உள்ள அலகுகள்',
            'Average Response Time': 'சராசரி பதில் நேரம்',
            'Statewide Network Nodes': 'மாநில அளவிலான நெட்வொர்க் முனையங்கள்',
            'Live System Telemetry': 'நேரடி அமைப்பு டெலிமெட்ரி',
            'Critical MICU on Standby': 'தயார்நிலையில் உள்ள MICU அவசர ஊர்திகள்',
            'Urban Patrol Units': 'நகர்ப்புற ரோந்து வாகனங்கள்',
            'Rapid ALS Responders': 'விரைவு ALS உதவியாளர்கள்',
            'Autonomous Dispatch Routing Active': 'தானியங்கி அனுப்புதல் வழித்தடம் இயங்குகிறது',
            'National Emergency Transit System': 'தேசிய அவசர போக்குவரத்து அமைப்பு',
            'Unified State CAD-OS Subsystems': 'ஒருங்கிணைந்த மாநில CAD-OS துணை அமைப்புகள்',

            // Citizen Requester & SOS
            'Emergency Transportation': 'அவசர போக்குவரத்து சேவைகள்',
            'REQUEST EMERGENCY AMBULANCE': 'அவசர ஆம்புலன்ஸ் கோருங்கள்',
            'Instant SOS Dispatch': 'உடனடி SOS அனுப்புதல்',
            'One-Touch Emergency Presets': 'ஒற்றைத் தொடுதல் அவசர விருப்பங்கள்',
            'Cardiac Arrest': 'மாரடைப்பு (கார்டியாக் அரெஸ்ட்)',
            'Road Trauma': 'சாலை விபத்து (ட்ராமா)',
            'Severe Stroke': 'பக்கவாதம் (ஸ்ட்ரோக்)',
            'Respiratory Failure': 'சுவாசக் கோளாறு',
            'Critical cardiac distress / CPR required': 'கடுமையான இதய பாதிப்பு / சிபிஆர் தேவை',
            'High-velocity collision / heavy hemorrhage': 'கடுமையான விபத்து / அதிக ரத்தப்போக்கு',
            'Sudden facial drooping, speech difficulty': 'முகம் ஒருபுறம் சாய்தல், பேச இயலாமை',
            'Acute asthma / oxygen saturation drop': 'தீவிர ஆஸ்துமா / ஆக்ஸிஜன் அளவு குறைதல்',
            'Request Emergency Transportation': 'அவசரப் போக்குவரத்தை கோருங்கள்',
            'Emergency Category': 'அவசரப் பிரிவு',
            'Select Category': 'பிரிவைத் தேர்ந்தெடுக்கவும்',
            'Description': 'விவரங்கள்',
            'Describe emergency situation and condition...': 'அவசர நிலை மற்றும் சூழலை விவரிக்கவும்...',
            'Pickup Location': 'ஏற்றுமிடம்',
            'Destination Location': 'சேருமிடம்',
            'Use My Current Location': 'எனது தற்போதைய இடத்தை பயன்படுத்தவும்',
            'Click on map to select pickup location': 'ஏற்றுமிடத்தை தேர்ந்தெடுக்க வரைபடத்தில் கிளிக் செய்யவும்',
            'Patient or Caller Information': 'நோயாளி அல்லது அழைப்பாளர் தகவல்',
            'Patient Name': 'நோயாளி பெயர்',
            'Patient Age': 'நோயாளி வயது',
            'Patient Gender': 'நோயாளி பாலினம்',
            'Male': 'ஆண்',
            'Female': 'பெண்',
            'Other': 'மற்றவை',
            'Submit Emergency Request': 'அவசர கோரிக்கையை சமர்ப்பிக்கவும்',
            'Cancel Request': 'கோரிக்கையை ரத்துசெய்',
            'Live Tracking': 'நேரடி கண்காணிப்பு',
            '12-Stage Visual Lifecycle & Biosensor Dossier': '12-நிலை காட்சிப் பதிவேடு & பயோசென்சார் ஆவணம்',
            'Assigned Vehicle': 'ஒதுக்கப்பட்ட வாகனம்',
            'Assigned Driver': 'ஒதுக்கப்பட்ட டிரைவர்',
            'Estimated Arrival Time': 'மதிப்பிடப்பட்ட வருகை நேரம் (ETA)',
            'Distance': 'தூரம்',
            'Vehicle Type': 'வாகன வகை',
            'Registration Number': 'பதிவு எண்',
            'Driver Contact': 'டிரைவர் தொலைபேசி எண்',
            'Track On Map': 'வரைபடத்தில் கண்காணிக்கவும்',
            'ABHA Health ID': 'ABHA சுகாதார எண்',
            'Heart Rate': 'இதயத் துடிப்பு வீதம்',
            'Blood Pressure': 'ரத்த அழுத்தம் (BP)',
            'SpO2 Saturation': 'ஆக்ஸிஜன் அளவு (SpO2)',
            'Live Biosensors Stream': 'நேரடி பயோசென்சார்கள் ஸ்ட்ரீம்',
            'Emergency Request History': 'அவசர கோரிக்கை வரலாறு',
            'No previous emergency requests found.': 'முந்தைய அவசர கோரிக்கைகள் எதுவும் இல்லை.',
            'Status': 'நிலை',
            'Created': 'உருவாக்கப்பட்டது',
            'Completed': 'நிறைவடைந்தது',
            'Cancelled': 'ரத்து செய்யப்பட்டது',

            // Dispatcher Console
            'Central Emergency Dispatch Console': 'மத்திய அவசர அனுப்புதல் பணியகம்',
            'Active Emergencies': 'செயலில் உள்ள அவசரநிலைகள்',
            'Available Vehicles': 'கிடைக்கும் வாகனங்கள்',
            'Hospital Capacity': 'மருத்துவமனை படுக்கை கொள்ளளவு',
            'Receiving Hospital Bed Diversion Status': 'மருத்துவமனைகளின் படுக்கை தயார்நிலை',
            'Dispatch Recommendations': 'அனுப்புதல் பரிந்துரைகள்',
            'MCDA Score': 'MCDA மதிப்பெண்',
            'Instant Dispatch': 'உடனடி அனுப்புதல்',
            'Override Allocation': 'ஒதுக்கீட்டை மேலெழுதவும்',
            'Live Dispatch Radar': 'நேரடி அனுப்புதல் ரேடார்',
            'Pending Emergencies Queue': 'நிலுவையில் உள்ள அவசரநிலைகளின் வரிசை',
            'Priority': 'முன்னுரிமை',
            'Category': 'பிரிவு',
            'Location': 'இடம்',
            'Elapsed Time': 'கடந்த நேரம்',
            'Actions': 'செயல்கள்',
            'Triage Level': 'ட்ரியேஜ் நிலை',
            'CRITICAL': 'மிக அவசரம் (கிரிட்டிகல்)',
            'HIGH': 'உயர் முன்னுரிமை',
            'MEDIUM': 'நடுத்தர முன்னுரிமை',
            'LOW': 'குறைந்த முன்னுரிமை',
            'SUBMITTED': 'சமர்ப்பிக்கப்பட்டது',
            'UNDER_REVIEW': 'பரிசீலனையில் உள்ளது',
            'SEARCHING_VEHICLES': 'வாகனங்கள் தேடப்படுகின்றன',
            'VEHICLE_ASSIGNED': 'வாகனம் ஒதுக்கப்பட்டது',
            'DRIVER_ACCEPTED': 'டிரைவர் ஏற்றுக்கொண்டார்',
            'EN_ROUTE_TO_PICKUP': 'ஏற்றுமிடத்திற்கு புறப்பட்டது',
            'ARRIVED_AT_PICKUP': 'ஏற்றுமிடத்தை அடைந்தது',
            'PATIENT_ONBOARD': 'நோயாளி வாகனத்தில் ஏற்றப்பட்டார்',
            'EN_ROUTE_TO_DESTINATION': 'மருத்துவமனைக்கு செல்கிறது',
            'UNFULFILLED': 'நிறைவேறவில்லை',
            'Clinical Override Justification': 'மருத்துவ முன்னுரிமை விளக்கம்',
            'Select Override Reason': 'காரணத்தைத் தேர்ந்தெடுக்கவும்',
            'Override & Force Dispatch': 'முன்னுரிமையுடன் அனுப்பு',
            'Cancel Override': 'ரத்துசெய்',
            'Distance to Scene': 'சம்பவ இடத்திற்கு தூரம்',
            'Travel Time': 'பயண நேரம்',
            'Capability Match': 'திறன் பொருத்தம்',
            'Coverage Score': 'கவரேஜ் மதிப்பெண்',
            'Availability': 'கிடைக்குந்தன்மை',

            // Driver HUD
            'Driver & Paramedic Console': 'டிரைவர் & மருத்துவ உதவியாளர் பணியகம்',
            'On Duty': 'பணியில் உள்ளார்',
            'Off Duty': 'பணியில் இல்லை',
            'Duty Status': 'பணி நிலை',
            'Vehicle Telemetry': 'வாகன டெலிமெட்ரி',
            'Active Emergency Mission': 'செயலில் உள்ள அவசர பணி',
            'No Active Mission Assigned': 'பணி எதுவும் ஒதுக்கப்படவில்லை',
            'Trip Progression': 'பயண முன்னேற்றம்',
            '1. Acknowledged': '1. ஏற்றுக்கொள்ளப்பட்டது',
            '2. Dispatched': '2. அனுப்பப்பட்டது',
            '3. En Route Scene': '3. சம்பவ இடத்திற்கு செல்கிறது',
            '4. Arrive Scene': '4. சம்பவ இடத்தை அடைந்தது',
            '5. Patient Onboard': '5. நோயாளி ஏற்றப்பட்டார்',
            '6. Transit ED': '6. அவசர சிகிச்சைப் பிரிவிற்கு செல்கிறது',
            '7. Handoff Complete': '7. ஒப்படைப்பு முடிந்தது',
            'Report Breakdown': 'பழுது அறிக்கை சமர்ப்பிக்கவும்',
            'Vehicle Breakdown or Inoperative': 'வாகன பழுது அல்லது செயலிழப்பு',
            'Green Wave Corridor Active': 'பச்சை அலை பாதை இயக்கத்தில் உள்ளது',
            'Emergency Signals Synchronized': 'அவசர போக்குவரத்து சிக்னல்கள் இணைக்கப்பட்டன',
            'Turn-by-turn Tactical Navigation': 'திருப்பத்திற்கு திருப்பம் வழிசெலுத்தல்',
            'Destination Hospital': 'சேரவேண்டிய மருத்துவமனை',
            'Patient Bedside Telemetry': 'நோயாளி படுக்கை டெலிமெட்ரி',
            'Broadcast GPS Beacon': 'ஜிபிஎஸ் இருப்பிடத்தை ஒளிபரப்பவும்',
            'GPS Beacon Transmitting Live': 'ஜிபிஎஸ் நேரடியாக ஒளிபரப்பப்படுகிறது',

            // Provider Fleet
            'Registered Fleet': 'பதிவு செய்யப்பட்ட வாகனங்கள்',
            'Employed Drivers': 'பணியமர்த்தப்பட்ட ஓட்டுநர்கள்',
            'Fleet Readiness': 'வாகன தயார்நிலை',
            'Add Emergency Vehicle': 'அவசர வாகனத்தைச் சேர்க்கவும்',
            'Register Vehicle': 'வாகனத்தைப் பதிவு செய்யவும்',
            'Vehicle Registration Number': 'வாகன பதிவு எண்',
            'Base Station': 'அடிப்படை நிலையம்',
            'Capacity': 'கொள்ளளவு',
            'Operational Status': 'செயல்பாட்டு நிலை',
            'AVAILABLE': 'கிடைக்கிறது',
            'BUSY': 'பயன்பாட்டில் உள்ளது',
            'MAINTENANCE': 'பராமரிப்பில் உள்ளது',
            'OFFLINE': 'ஆஃப்லைன்',
            'Narcotics Vault': 'மருந்து பெட்டகம்',
            'CDSCO Biometric Lock': 'CDSCO பயோமெட்ரிக் பூட்டு',
            'Controlled Substances Audit': 'கட்டுப்படுத்தப்பட்ட மருந்துகள் தணிக்கை',
            'Save Vehicle': 'வாகனத்தை சேமிக்கவும்',
            'Close': 'மூடவும்',

            // Analytics & Audit
            'Operational Analytics': 'செயல்பாட்டு பகுப்பாய்வு',
            'Audit Trail Logs': 'தணிக்கை பதிவு விவரங்கள்',
            'Integration Status': 'இணைப்பு நிலை',
            'Response Velocity': 'பதில் வேகம்',
            'Target Compliance Rate': 'இலக்கு இணக்க விகிதம்',
            'Total Emergencies Serviced': 'மொத்த சேவை செய்யப்பட்ட அவசரநிலைகள்',
            'Fleet Utilization Rate': 'வாகன பயன்பாட்டு விகிதம்',
            'Emergency Priority Distribution': 'அவசர முன்னுரிமை பகிர்வு',
            'Emergency Category Distribution': 'அவசரப் பிரிவு பகிர்வு',
            'Fleet Status Overview': 'வாகனங்களின் நிலை கண்ணோட்டம்',
            'Cryptographic Merkle Root Verification': 'கிரிப்டோகிராஃபிக் மெர்கில் ரூட் சரிபார்ப்பு',
            'Immutable Audit Trail': 'மாற்ற முடியாத தணிக்கை பாதை',
            'Audit Hash Verified': 'தணிக்கை ஹாஷ் சரிபார்க்கப்பட்டது',
            'Timestamp': 'நேர முத்திரை',
            'Action': 'செயல்பாடு',
            'Actor': 'பயனர்',
            'Resource': 'வளங்கள்',
            'Details': 'விவரங்கள்',
            'IP Address': 'ஐபி முகவரி'
        }
    };

    let currentLang = localStorage.getItem('rajya_raksha_lang') || 'en';

    function shouldSkip(node) {
        if (!node || !node.parentElement) return true;
        const parent = node.parentElement;
        const tag = parent.tagName;
        if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEXTAREA'].includes(tag)) return true;
        if (parent.classList && (
            parent.classList.contains('material-symbols-outlined') ||
            parent.classList.contains('notranslate') ||
            (parent.classList.contains('font-mono') && node.nodeValue && node.nodeValue.includes(':') && /\d{2}:\d{2}/.test(node.nodeValue))
        )) return true;
        if (parent.closest('.notranslate')) return true;
        return false;
    }

    function translateDOM(root, lang) {
        if (!root) root = document.body;
        if (!root) return;

        // TreeWalker for text nodes
        const walker = document.createTreeWalker(
            root,
            NodeFilter.SHOW_TEXT,
            {
                acceptNode: function (node) {
                    if (shouldSkip(node)) return NodeFilter.FILTER_REJECT;
                    if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_SKIP;
                    return NodeFilter.FILTER_ACCEPT;
                }
            }
        );

        const nodes = [];
        let currNode;
        while ((currNode = walker.nextNode())) {
            nodes.push(currNode);
        }

        nodes.forEach(node => {
            if (node._origText === undefined) {
                node._origText = node.nodeValue;
            }
            if (lang === 'en') {
                node.nodeValue = node._origText;
            } else {
                const raw = node._origText;
                const trimmed = raw.trim();
                const dict = translations[lang];
                if (dict && dict[trimmed]) {
                    node.nodeValue = raw.replace(trimmed, dict[trimmed]);
                } else if (dict) {
                    // Try case-insensitive or partial word matches for common phrases
                    for (const [k, v] of Object.entries(dict)) {
                        if (k.length > 3 && raw.includes(k)) {
                            node.nodeValue = node.nodeValue.replace(k, v);
                        }
                    }
                }
            }
        });

        // Translate Placeholders
        const inputs = root.querySelectorAll('input[placeholder], textarea[placeholder]');
        inputs.forEach(input => {
            if (input._origPlaceholder === undefined) {
                input._origPlaceholder = input.placeholder;
            }
            if (lang === 'en') {
                input.placeholder = input._origPlaceholder;
            } else {
                const trimmed = input._origPlaceholder.trim();
                const dict = translations[lang];
                if (dict && dict[trimmed]) {
                    input.placeholder = dict[trimmed];
                }
            }
        });

        // Translate button values
        const buttons = root.querySelectorAll('input[type="submit"], input[type="button"]');
        buttons.forEach(btn => {
            if (btn._origValue === undefined) {
                btn._origValue = btn.value;
            }
            if (lang === 'en') {
                btn.value = btn._origValue;
            } else {
                const trimmed = btn._origValue.trim();
                const dict = translations[lang];
                if (dict && dict[trimmed]) {
                    btn.value = dict[trimmed];
                }
            }
        });

        // Translate select options (excluding the language selector itself)
        const selects = root.querySelectorAll('select:not(#language-selector)');
        selects.forEach(sel => {
            Array.from(sel.options).forEach(opt => {
                if (opt._origText === undefined) {
                    opt._origText = opt.text;
                }
                if (lang === 'en') {
                    opt.text = opt._origText;
                } else {
                    const trimmed = opt._origText.trim();
                    const dict = translations[lang];
                    if (dict && dict[trimmed]) {
                        opt.text = dict[trimmed];
                    }
                }
            });
        });
    }

    window.setAppLanguage = function (lang) {
        currentLang = lang;
        localStorage.setItem('rajya_raksha_lang', lang);
        document.documentElement.lang = lang;

        const selector = document.getElementById('language-selector');
        if (selector && selector.value !== lang) {
            selector.value = lang;
        }

        translateDOM(document.body, lang);
        window.dispatchEvent(new CustomEvent('app:language-changed', { detail: { lang } }));
        console.log('[Rajya Raksha i18n] Language switched to:', lang);
    };

    // Initialization
    function initI18n() {
        const selector = document.getElementById('language-selector');
        const savedLang = localStorage.getItem('rajya_raksha_lang') || 'en';

        if (selector) {
            selector.value = savedLang;
            selector.addEventListener('change', function () {
                window.setAppLanguage(this.value);
            });
        }

        if (savedLang && savedLang !== 'en') {
            window.setAppLanguage(savedLang);
        }

        // Observer for dynamically added cards/tables (e.g. via WebSocket)
        let debounceTimer;
        const observer = new MutationObserver(function () {
            if (currentLang === 'en') return;
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                translateDOM(document.body, currentLang);
            }, 80);
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initI18n);
    } else {
        initI18n();
    }
})();
