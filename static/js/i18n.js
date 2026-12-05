// i18n.js - Sovereign Multilingual Engine for Emergency Transportation Platform
// Complete Client-Side Localized Translation Engine
// Supports: English (en), Telugu (te), Hindi (hi), Tamil (ta)

(function () {
    'use strict';

    const translations = {
        te: {
            // Header & Brand
            'EMERGENCY TRANSPORT': 'అత్యవసర రవాణా',
            'Smart Dispatch & Ambulance Platform': 'స్మార్ట్ డిస్పాచ్ & అంబులెన్స్ ప్లాట్‌ఫారమ్',
            '24/7 Emergency Dispatch Helpline: 108 / 112 • Central Ambulance Fleet Network': '24/7 అత్యవసర హెల్ప్‌లైన్: 108 / 112 • కేంద్రీయ అంబులెన్స్ నెట్‌వర్క్',
            'System Operational': 'సిస్టమ్ పనిచేస్తోంది',
            'Live GPS Tracking Active': 'ప్రత్యక్ష GPS ట్రాకింగ్ సక్రియం',
            'Emergency Transportation Platform': 'అత్యవసర రవాణా ప్లాట్‌ఫారమ్',
            'Rapid Dispatch System': 'వేగవంతమైన డిస్పాచ్ వ్యవస్థ',
            'Available 24/7 Nationwide': 'దేశవ్యాప్తంగా 24/7 అందుబాటులో ఉంది',
            'All Rights Reserved': 'సర్వ హక్కులు ప్రత్యేకించబడ్డాయి',
            'Emergency Helpline:': 'అత్యవసర హెల్ప్‌లైన్:',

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
            'Full Name': 'పూర్తి పేరు',
            'Phone Number': 'ఫోన్ నంబర్',
            'Select Your Role': 'మీ పాత్రను ఎంచుకోండి',
            'Sign In': 'లాగిన్ అవ్వండి',
            'Register': 'నమోదు చేసుకోండి',
            'Quick 1-Click Role Login': 'శీఘ్ర 1-క్లిక్ లాగిన్',
            'Citizen': 'పౌరుడు',
            'Dispatcher': 'డిస్పాచర్',
            'Provider': 'వాహన ప్రదాత',
            'Driver': 'డ్రైవర్',
            'System Administrator': 'సిస్టమ్ అడ్మినిస్ట్రేటర్',
            'Explore System Portals': 'సిస్టమ్ పోర్టల్‌లను అన్వేషించండి',
            'Average Response Time': 'సగటు స్పందన సమయం',
            'Active Ambulances': 'క్రియాశీల అంబులెన్స్‌లు',
            'Connected Hospitals': 'కనెక్ట్ చేయబడిన ఆసుపత్రులు',
            'GPS Live Accuracy': 'GPS లైవ్ ఖచ్చితత్వం',

            // Citizen Requester & SOS
            'Emergency Transportation': 'అత్యవసర రవాణా సేవలు',
            'REQUEST EMERGENCY AMBULANCE': 'అత్యవసర అంబులెన్స్ అభ్యర్థించండి',
            'Instant Emergency SOS': 'తక్షణ అత్యవసర SOS',
            'Live Ambulance Tracking': 'ప్రత్యక్ష అంబులెన్స్ ట్రాకింగ్',
            'Smart Vehicle Allocation': 'స్మార్ట్ వాహన కేటాయింపు',
            'Hospital Coordination': 'ఆసుపత్రి సమన్వయం',
            'Or Select a Medical Emergency Preset': 'లేదా వైద్య అత్యవసర పరిస్థితిని ఎంచుకోండి',
            'Cardiac Arrest': 'గుండెపోటు (కార్డియాక్ అరెస్ట్)',
            'Road Trauma': 'రోడ్డు ప్రమాదం (ట్రామా)',
            'Severe Stroke': 'తీవ్రమైన పక్షవాతం (స్ట్రోక్)',
            'Respiratory Trouble': 'శ్వాసకోశ సమస్య',
            'Severe chest pain / heart attack': 'తీవ్రమైన గుండె నొప్పి / గుండెపోటు',
            'Vehicle accident / severe bleeding': 'వాహన ప్రమాదం / అధిక రక్తస్రావం',
            'Facial weakness / speech difficulty': 'ముఖం వంకరపోవడం / మాట్లాడటం కష్టం',
            'Severe asthma / shortness of breath': 'తీవ్రమైన ఆస్తమా / శ్వాస తీసుకోవడంలో ఇబ్బంది',
            'Request Emergency Transportation': 'అత్యవసర రవాణాను అభ్యర్థించండి',
            'Emergency Category': 'అత్యవసర వర్గం',
            'Number of Patients': 'రోగుల సంఖ్య',
            'Caller Name': 'కాలర్ పేరు',
            'Contact Phone Number': 'సంప్రదింపు ఫోన్ నంబర్',
            'Patient Name (Optional)': 'రోగి పేరు (ఐచ్ఛికం)',
            'Symptoms / Condition': 'లక్షణాలు / పరిస్థితి',
            'Pickup Location': 'పికప్ లొకేషన్',
            'Use My Current Location': 'నా ప్రస్తుత స్థానాన్ని ఉపయోగించండి',
            'Submit Emergency Request': 'అత్యవసర అభ్యర్థనను సమర్పించండి',
            'Cancel Request': 'అభ్యర్థనను రద్దు చేయండి',
            'Active Emergency In Progress': 'అత్యవసర పరిస్థితి కొనసాగుతోంది',
            'Track Ambulance Live': 'అంబులెన్స్‌ను లైవ్‌లో ట్రాక్ చేయండి',
            'Ambulance Dispatch Status': 'అంబులెన్స్ డిస్పాచ్ స్థితి',
            '1. Request Sent': '1. అభ్యర్థన పంపబడింది',
            '2. Assigned': '2. కేటాయించబడింది',
            '3. On the Way': '3. మార్గంలో ఉంది',
            '4. At Pickup': '4. పికప్ వద్దకు చేరుకుంది',
            '5. Completed': '5. పూర్తయింది',
            'Assigned Ambulance': 'కేటాయించిన అంబులెన్స్',
            'Call Driver': 'డ్రైవర్‌కు కాల్ చేయండి',
            'Call Ambulance Driver': 'అంబులెన్స్ డ్రైవర్‌కు కాల్ చేయండి',
            'Your Emergency Request History': 'మీ అత్యవసర అభ్యర్థనల చరిత్ర',

            // Dispatcher Console
            'Central Emergency Dispatch Console': 'కేంద్ర అత్యవసర డిస్పాచ్ కన్సోల్',
            'Active Emergencies': 'క్రియాశీల అత్యవసరాలు',
            'Available Ambulances': 'అందుబాటులో ఉన్న అంబులెన్స్‌లు',
            'Avg Response Time': 'సగటు ప్రతిస్పందన సమయం',
            'Fleet Utilization': 'వాహనాల వినియోగం',
            'Live Dispatch Radar Map': 'ప్రత్యక్ష డిస్పాచ్ రాడార్ మ్యాప్',
            'Emergency Incident': 'అత్యవసర సంఘటన',
            'Ambulance': 'అంబులెన్స్',
            'Recommended Ambulance': 'సిఫార్సు చేయబడిన అంబులెన్స్',
            'Estimated Arrival': 'చేరే అంచనా సమయం',
            'Distance to Incident': 'సంఘటన స్థలానికి దూరం',
            'On-Duty Driver': 'డ్యూటీలో ఉన్న డ్రైవర్',
            'Dispatch Ambulance Now': 'అంబులెన్స్‌ను ఇప్పుడే డిస్పాచ్ చేయండి',
            'Override': 'మాన్యువల్ ఎంపిక',
            'Manual Vehicle Assignment': 'మాన్యువల్ వాహన కేటాయింపు',
            'Fleet Standby': 'స్టాండ్‌బై అంబులెన్స్‌లు',
            'Emergency Receiving Hospitals': 'అత్యవసర చికిత్స ఆసుపత్రులు',

            // Driver Console
            'Driver & Paramedic Console': 'డ్రైవర్ & పారామెడిక్ కన్సోల్',
            'ON DUTY': 'డ్యూటీలో ఉన్నారు',
            'OFF DUTY': 'డ్యూటీలో లేరు',
            'Go Off Duty': 'డ్యూటీ ముగించండి',
            'Go On Duty': 'డ్యూటీ ప్రారంభించండి',
            'Sync GPS': 'GPS సింక్ చేయండి',
            'Live GPS Telemetry Active': 'ప్రత్యక్ష GPS టెలిమెట్రీ సక్రియం',
            '1. Acknowledged': '1. అంగీకరించబడింది',
            '2. Start Driving': '2. బయలుదేరండి',
            '3. Arrived Scene': '3. ఘటనా స్థలానికి చేరుకున్నారు',
            '4. Patient Inside': '4. రోగి వాహనంలో ఉన్నారు',
            '5. Drive to ER': '5. ఆసుపత్రికి బయలుదేరారు',
            '6. Complete Trip': '6. ట్రిప్ పూర్తయింది',
            'Call Caller / Patient': 'కాలర్ / రోగికి కాల్ చేయండి',
            'Destination Hospital': 'చేరాల్సిన ఆసుపత్రి',
            'Tactical Incident Map': 'సంఘటన మ్యాప్',

            // Fleet Provider
            'Ambulance Fleet & Driver Management': 'అంబులెన్స్ సముదాయం & డ్రైవర్ నిర్వహణ',
            'Add Emergency Vehicle': 'కొత్త అంబులెన్స్‌ను జోడించండి',
            'Registered Fleet': 'నమోదిత వాహన శ్రేణి',
            'Available Now': 'ఇప్పుడు అందుబాటులో ఉన్నాయి',
            'On Active Trips': 'యాక్టివ్ ట్రిప్‌లలో ఉన్నాయి',
            'Employed Drivers': 'నియమించబడిన డ్రైవర్లు',
            'Registered Fleet Roster': 'నమోదిత అంబులెన్స్‌ల జాబితా',
            'Employed Drivers & Paramedics': 'నియమించబడిన డ్రైవర్లు & పారామెడిక్స్',

            // Analytics & Audit
            'Operational Analytics': 'ఆపరేషనల్ విశ్లేషణలు',
            'Audit Trail Logs': 'ఆడిట్ ట్రయల్ లాగ్‌లు',
            'System Architecture & Integration Status': 'సిస్టమ్ ఆర్కిటెక్చర్ & ఇంటిగ్రేషన్ స్థితి',
            'Emergencies by Category': 'వర్గం వారీగా అత్యవసరాలు',
            'Priority Stratification': 'ప్రాధాన్యతల పంపిణీ',
            'Hourly Response Velocity (Mins)': 'గంటల వారీగా ప్రతిస్పందన వేగం (నిమిషాలు)'
        },
        hi: {
            // Header & Brand
            'EMERGENCY TRANSPORT': 'आपातकालीन परिवहन',
            'Smart Dispatch & Ambulance Platform': 'स्मार्ट डिस्पैच एवं एम्बुलेंस प्लेटफ़ॉर्म',
            '24/7 Emergency Dispatch Helpline: 108 / 112 • Central Ambulance Fleet Network': '24/7 आपातकालीन हेल्पलाइन: 108 / 112 • केंद्रीय एम्बुलेंस नेटवर्क',
            'System Operational': 'सिस्टम सक्रिय है',
            'Live GPS Tracking Active': 'लाइव जीपीएस ट्रैकिंग सक्रिय',
            'Emergency Transportation Platform': 'आपातकालीन परिवहन प्लेटफ़ॉर्म',
            'Rapid Dispatch System': 'त्वरित प्रेषण प्रणाली',
            'Available 24/7 Nationwide': 'देशभर में 24/7 उपलब्ध',
            'All Rights Reserved': 'सर्वाधिकार सुरक्षित',
            'Emergency Helpline:': 'आपातकालीन हेल्पलाइन:',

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
            'Full Name': 'पूरा नाम',
            'Phone Number': 'फोन नंबर',
            'Select Your Role': 'अपनी भूमिका चुनें',
            'Sign In': 'साइन इन करें',
            'Register': 'पंजीकरण करें',
            'Quick 1-Click Role Login': 'त्वरित 1-क्लिक लॉगिन',
            'Citizen': 'नागरिक',
            'Dispatcher': 'डिस्पैचर',
            'Provider': 'फ्लीट प्रदाता',
            'Driver': 'ड्राइवर',
            'System Administrator': 'सिस्टम प्रशासक',
            'Explore System Portals': 'सिस्टम पोर्टल देखें',
            'Average Response Time': 'औसत प्रतिक्रिया समय',
            'Active Ambulances': 'सक्रिय एम्बुलेंस',
            'Connected Hospitals': 'संबद्ध अस्पताल',
            'GPS Live Accuracy': 'जीपीएस लाइव सटीकता',

            // Citizen Requester & SOS
            'Emergency Transportation': 'आपातकालीन परिवहन सेवाएं',
            'REQUEST EMERGENCY AMBULANCE': 'आपातकालीन एम्बुलेंस का अनुरोध करें',
            'Instant Emergency SOS': 'त्वरित आपातकालीन एसओएस',
            'Live Ambulance Tracking': 'लाइव एम्बुलेंस ट्रैकिंग',
            'Smart Vehicle Allocation': 'स्मार्ट वाहन आवंटन',
            'Hospital Coordination': 'अस्पताल समन्वय',
            'Or Select a Medical Emergency Preset': 'या मेडिकल आपात स्थिति चुनें',
            'Cardiac Arrest': 'हृदय गति रुकना (कार्डियक अरेस्ट)',
            'Road Trauma': 'सड़क दुर्घटना (ट्रॉमा)',
            'Severe Stroke': 'गंभीर स्ट्रोक (लकवा)',
            'Respiratory Trouble': 'श्वसन समस्या',
            'Severe chest pain / heart attack': 'गंभीर सीने में दर्द / दिल का दौरा',
            'Vehicle accident / severe bleeding': 'वाहन दुर्घटना / भारी रक्तस्राव',
            'Facial weakness / speech difficulty': 'चेहरे की कमजोरी / बोलने में कठिनाई',
            'Severe asthma / shortness of breath': 'गंभीर अस्थमा / सांस लेने में तकलीफ',
            'Request Emergency Transportation': 'आपातकालीन परिवहन का अनुरोध करें',
            'Emergency Category': 'आपातकालीन श्रेणी',
            'Number of Patients': 'मरीजों की संख्या',
            'Caller Name': 'कॉलर का नाम',
            'Contact Phone Number': 'संपर्क फोन नंबर',
            'Patient Name (Optional)': 'मरीज का नाम (वैकल्पिक)',
            'Symptoms / Condition': 'लक्षण / स्थिति',
            'Pickup Location': 'पिकअप स्थान',
            'Use My Current Location': 'मेरे वर्तमान स्थान का उपयोग करें',
            'Submit Emergency Request': 'आपातकालीन अनुरोध सबमिट करें',
            'Cancel Request': 'अनुरोध रद्द करें',
            'Active Emergency In Progress': 'सक्रिय आपात स्थिति प्रगति पर है',
            'Track Ambulance Live': 'एम्बुलेंस को लाइव ट्रैक करें',
            'Ambulance Dispatch Status': 'एम्बुलेंस प्रेषण स्थिति',
            '1. Request Sent': '1. अनुरोध भेजा गया',
            '2. Assigned': '2. आवंटित हुआ',
            '3. On the Way': '3. रास्ते में है',
            '4. At Pickup': '4. पिकअप पर पहुंचा',
            '5. Completed': '5. पूर्ण हुआ',
            'Assigned Ambulance': 'आवंटित एम्बुलेंस',
            'Call Driver': 'ड्राइवर को कॉल करें',
            'Call Ambulance Driver': 'एम्बुलेंस ड्राइवर को कॉल करें',
            'Your Emergency Request History': 'आपका आपातकालीन अनुरोध इतिहास',

            // Dispatcher Console
            'Central Emergency Dispatch Console': 'केंद्रीय आपातकालीन प्रेषण कंसोल',
            'Active Emergencies': 'सक्रिय आपात स्थिति',
            'Available Ambulances': 'उपलब्ध एम्बुलेंस',
            'Avg Response Time': 'औसत प्रतिक्रिया समय',
            'Fleet Utilization': 'फ्लीट उपयोग दर',
            'Live Dispatch Radar Map': 'लाइव डिस्पैच रडार मैप',
            'Emergency Incident': 'आपातकालीन घटना',
            'Ambulance': 'एम्बुलेंस',
            'Recommended Ambulance': 'अनुशंसित एम्बुलेंस',
            'Estimated Arrival': 'अनुमानित आगमन समय',
            'Distance to Incident': 'घटनास्थल तक की दूरी',
            'On-Duty Driver': 'ड्यूटी पर तैनात ड्राइवर',
            'Dispatch Ambulance Now': 'एम्बुलेंस अभी प्रेषित करें',
            'Override': 'मैन्युअल चयन',
            'Manual Vehicle Assignment': 'मैन्युअल वाहन आवंटन',
            'Fleet Standby': 'स्टैंडबाय एम्बुलेंस',
            'Emergency Receiving Hospitals': 'आपातकालीन प्राप्तकर्ता अस्पताल',

            // Driver Console
            'Driver & Paramedic Console': 'ड्राइवर एवं पैरामेडिक कंसोल',
            'ON DUTY': 'ड्यूटी पर',
            'OFF DUTY': 'ड्यूटी से बाहर',
            'Go Off Duty': 'ड्यूटी समाप्त करें',
            'Go On Duty': 'ड्यूटी शुरू करें',
            'Sync GPS': 'जीपीएस सिंक करें',
            'Live GPS Telemetry Active': 'लाइव जीपीएस टेलीमेट्री सक्रिय',
            '1. Acknowledged': '1. स्वीकार किया',
            '2. Start Driving': '2. रवाना हों',
            '3. Arrived Scene': '3. घटनास्थल पहुंचे',
            '4. Patient Inside': '4. मरीज सवार हुआ',
            '5. Drive to ER': '5. अस्पताल रवाना',
            '6. Complete Trip': '6. यात्रा पूर्ण',
            'Call Caller / Patient': 'कॉलर / मरीज को कॉल करें',
            'Destination Hospital': 'गंतव्य अस्पताल',
            'Tactical Incident Map': 'घटना मानचित्र',

            // Fleet Provider
            'Ambulance Fleet & Driver Management': 'एम्बुलेंस बेड़ा एवं ड्राइवर प्रबंधन',
            'Add Emergency Vehicle': 'आपातकालीन वाहन जोड़ें',
            'Registered Fleet': 'पंजीकृत बेड़ा',
            'Available Now': 'अब उपलब्ध',
            'On Active Trips': 'सक्रिय यात्राओं पर',
            'Employed Drivers': 'कार्यरत ड्राइवर',
            'Registered Fleet Roster': 'पंजीकृत एम्बुलेंस सूची',
            'Employed Drivers & Paramedics': 'कार्यरत ड्राइवर एवं पैरामेडिक्स',

            // Analytics & Audit
            'Operational Analytics': 'परिचालन विश्लेषण',
            'Audit Trail Logs': 'ऑडिट ट्रेल लॉग्स',
            'System Architecture & Integration Status': 'सिस्टम आर्किटेक्चर एवं एकीकरण स्थिति',
            'Emergencies by Category': 'श्रेणी अनुसार आपात स्थिति',
            'Priority Stratification': 'प्राथमिकता वितरण',
            'Hourly Response Velocity (Mins)': 'घंटेवार प्रतिक्रिया वेग (मिनट)'
        },
        ta: {
            // Header & Brand
            'EMERGENCY TRANSPORT': 'அவசர போக்குவரத்து',
            'Smart Dispatch & Ambulance Platform': 'ஸ்மார்ட் அனுப்புதல் & ஆம்புலன்ஸ் தளம்',
            '24/7 Emergency Dispatch Helpline: 108 / 112 • Central Ambulance Fleet Network': '24/7 அவசர உதவி எண்: 108 / 112 • மத்திய ஆம்புலன்ஸ் நெட்வொர்க்',
            'System Operational': 'அமைப்பு இயங்குகிறது',
            'Live GPS Tracking Active': 'நேரடி ஜிபிஎஸ் கண்காணிப்பு இயங்குகிறது',
            'Emergency Transportation Platform': 'அவசர போக்குவரத்து தளம்',
            'Rapid Dispatch System': 'விரைவு அனுப்புதல் அமைப்பு',
            'Available 24/7 Nationwide': 'நாடு முழுவதும் 24/7 கிடைக்கும்',
            'All Rights Reserved': 'அனைத்து உரிமைகளும் பாதுகாக்கப்பட்டவை',
            'Emergency Helpline:': 'அவசர உதவி எண்:',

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
            'Full Name': 'முழு பெயர்',
            'Phone Number': 'தொலைபேசி எண்',
            'Select Your Role': 'உங்கள் பங்கைத் தேர்ந்தெடுக்கவும்',
            'Sign In': 'உள்நுழையவும்',
            'Register': 'பதிவு செய்யவும்',
            'Quick 1-Click Role Login': 'விரைவு 1-கிளிக் உள்நுழைவு',
            'Citizen': 'குடிமகன்',
            'Dispatcher': 'அனுப்புநர்',
            'Provider': 'வாகன வழங்குநர்',
            'Driver': 'டிரைவர்',
            'System Administrator': 'கணினி நிர்வாகி',
            'Explore System Portals': 'அமைப்பு போர்டல்களைப் பார்வையிடவும்',
            'Average Response Time': 'சராசரி பதில் நேரம்',
            'Active Ambulances': 'செயலில் உள்ள ஆம்புலன்ஸ்கள்',
            'Connected Hospitals': 'இணைக்கப்பட்ட மருத்துவமனைகள்',
            'GPS Live Accuracy': 'ஜிபிஎஸ் நேரடி துல்லியம்',

            // Citizen Requester & SOS
            'Emergency Transportation': 'அவசர போக்குவரத்து சேவைகள்',
            'REQUEST EMERGENCY AMBULANCE': 'அவசர ஆம்புலன்ஸ் கோருங்கள்',
            'Instant Emergency SOS': 'உடனடி அவசர SOS',
            'Live Ambulance Tracking': 'நேரடி ஆம்புலன்ஸ் கண்காணிப்பு',
            'Smart Vehicle Allocation': 'ஸ்மார்ட் வாகன ஒதுக்கீடு',
            'Hospital Coordination': 'மருத்துவமனை ஒருங்கிணைப்பு',
            'Or Select a Medical Emergency Preset': 'அல்லது மருத்துவ அவசர நிலையைத் தேர்ந்தெடுக்கவும்',
            'Cardiac Arrest': 'மாரடைப்பு (கார்டியாக் அரெஸ்ட்)',
            'Road Trauma': 'சாலை விபத்து (ட்ராமா)',
            'Severe Stroke': 'பக்கவாதம் (ஸ்ட்ரோக்)',
            'Respiratory Trouble': 'சுவாசக் கோளாறு',
            'Severe chest pain / heart attack': 'கடுமையான நெஞ்சு வலி / மாரடைப்பு',
            'Vehicle accident / severe bleeding': 'வாகன விபத்து / அதிக ரத்தப்போக்கு',
            'Facial weakness / speech difficulty': 'முக பலவீனம் / பேச இயலாமை',
            'Severe asthma / shortness of breath': 'தீவிர ஆஸ்துமா / மூச்சுத்திணறல்',
            'Request Emergency Transportation': 'அவசரப் போக்குவரத்தை கோருங்கள்',
            'Emergency Category': 'அவசரப் பிரிவு',
            'Number of Patients': 'நோயாளிகளின் எண்ணிக்கை',
            'Caller Name': 'அழைப்பாளர் பெயர்',
            'Contact Phone Number': 'தொடர்பு தொலைபேசி எண்',
            'Patient Name (Optional)': 'நோயாளி பெயர் (விருப்பமானது)',
            'Symptoms / Condition': 'அறிகுறிகள் / நிலை',
            'Pickup Location': 'ஏற்றுமிடம்',
            'Use My Current Location': 'எனது தற்போதைய இடத்தை பயன்படுத்தவும்',
            'Submit Emergency Request': 'அவசர கோரிக்கையை சமர்ப்பிக்கவும்',
            'Cancel Request': 'கோரிக்கையை ரத்துசெய்',
            'Active Emergency In Progress': 'அவசர நிலை செயல்பாட்டில் உள்ளது',
            'Track Ambulance Live': 'ஆம்புலன்ஸை நேரடியாகக் கண்காணிக்கவும்',
            'Ambulance Dispatch Status': 'ஆம்புலன்ஸ் அனுப்புதல் நிலை',
            '1. Request Sent': '1. கோரிக்கை அனுப்பப்பட்டது',
            '2. Assigned': '2. ஒதுக்கப்பட்டது',
            '3. On the Way': '3. வழியில் உள்ளது',
            '4. At Pickup': '4. ஏற்றுமிடத்தை அடைந்தது',
            '5. Completed': '5. முடிந்தது',
            'Assigned Ambulance': 'ஒதுக்கப்பட்ட ஆம்புலன்ஸ்',
            'Call Driver': 'டிரைவரை அழைக்கவும்',
            'Call Ambulance Driver': 'ஆம்புலன்ஸ் ஓட்டுநரை அழைக்கவும்',
            'Your Emergency Request History': 'உங்கள் அவசர கோரிக்கை வரலாறு',

            // Dispatcher Console
            'Central Emergency Dispatch Console': 'மத்திய அவசர அனுப்புதல் பணியகம்',
            'Active Emergencies': 'செயலில் உள்ள அவசரநிலைகள்',
            'Available Ambulances': 'கிடைக்கும் ஆம்புலன்ஸ்கள்',
            'Avg Response Time': 'சராசரி பதில் நேரம்',
            'Fleet Utilization': 'வாகன பயன்பாட்டு விகிதம்',
            'Live Dispatch Radar Map': 'நேரடி அனுப்புதல் வரைபடம்',
            'Emergency Incident': 'அவசர சம்பவம்',
            'Ambulance': 'ஆம்புலன்ஸ்',
            'Recommended Ambulance': 'பரிந்துரைக்கப்பட்ட ஆம்புலன்ஸ்',
            'Estimated Arrival': 'மதிப்பிடப்பட்ட வருகை நேரம்',
            'Distance to Incident': 'சம்பவ இடத்திற்கு தூரம்',
            'On-Duty Driver': 'பணியில் உள்ள டிரைவர்',
            'Dispatch Ambulance Now': 'ஆம்புலன்ஸை உடனே அனுப்புக',
            'Override': 'கைமுறை தேர்வு',
            'Manual Vehicle Assignment': 'கைமுறை வாகன ஒதுக்கீடு',
            'Fleet Standby': 'தயார்நிலையில் உள்ள ஆம்புலன்ஸ்கள்',
            'Emergency Receiving Hospitals': 'அவசர சிகிச்சை பெறும் மருத்துவமனைகள்',

            // Driver Console
            'Driver & Paramedic Console': 'டிரைவர் & மருத்துவ உதவியாளர் பணியகம்',
            'ON DUTY': 'பணியில் உள்ளார்',
            'OFF DUTY': 'பணியில் இல்லை',
            'Go Off Duty': 'பணியை முடிக்கவும்',
            'Go On Duty': 'பணியைத் தொடங்கவும்',
            'Sync GPS': 'ஜிபிஎஸ் இணைக்கவும்',
            'Live GPS Telemetry Active': 'நேரடி ஜிபிஎஸ் டெலிமெட்ரி இயங்குகிறது',
            '1. Acknowledged': '1. ஏற்றுக்கொள்ளப்பட்டது',
            '2. Start Driving': '2. புறப்படவும்',
            '3. Arrived Scene': '3. சம்பவ இடத்தை அடைந்தது',
            '4. Patient Inside': '4. நோயாளி ஏற்றப்பட்டார்',
            '5. Drive to ER': '5. மருத்துவமனை செல்கிறது',
            '6. Complete Trip': '6. பயணம் முடிந்தது',
            'Call Caller / Patient': 'அழைப்பாளர் / நோயாளியை அழைக்கவும்',
            'Destination Hospital': 'சேரவேண்டிய மருத்துவமனை',
            'Tactical Incident Map': 'சம்பவ வரைபடம்',

            // Fleet Provider
            'Ambulance Fleet & Driver Management': 'ஆம்புலன்ஸ் வாகனக் குழு & ஓட்டுநர் மேலாண்மை',
            'Add Emergency Vehicle': 'அவசர வாகனத்தைச் சேர்க்கவும்',
            'Registered Fleet': 'பதிவு செய்யப்பட்ட வாகனங்கள்',
            'Available Now': 'இப்போது கிடைக்கிறது',
            'On Active Trips': 'பயன்பாட்டில் உள்ளது',
            'Employed Drivers': 'பணியமர்த்தப்பட்ட ஓட்டுநர்கள்',
            'Registered Fleet Roster': 'பதிவு செய்யப்பட்ட ஆம்புலன்ஸ் பட்டியல்',
            'Employed Drivers & Paramedics': 'பணியமர்த்தப்பட்ட ஓட்டுநர்கள் & அவசர பணியாளர்கள்',

            // Analytics & Audit
            'Operational Analytics': 'செயல்பாட்டு பகுப்பாய்வு',
            'Audit Trail Logs': 'தணிக்கை பதிவு விவரங்கள்',
            'System Architecture & Integration Status': 'கணினி கட்டமைப்பு & இணைப்பு நிலை',
            'Emergencies by Category': 'பிரிவு வாரியாக அவசரநிலைகள்',
            'Priority Stratification': 'முன்னுரிமை பகிர்வு',
            'Hourly Response Velocity (Mins)': 'மணிநேர பதில் வேகம் (நிமிடம்)'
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
        console.log('[Emergency i18n] Language set to:', lang);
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
