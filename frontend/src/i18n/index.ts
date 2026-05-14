import i18n from "i18next";
import { initReactI18next } from "react-i18next";

i18n.use(initReactI18next).init({
  fallbackLng: "en",
  interpolation: {
    escapeValue: false,
  },
  resources: {
    en: {
      translation: {
        appName: "Enterprise AI Banking",
        dashboard: "Dashboard",
        documents: "Documents",
        loans: "Loan eligibility",
        assistant: "AI assistant",
        applications: "Applications",
        analytics: "Analytics",
        alerts: "Alerts",
        profile: "Profile",
      },
    },
    hi: {
      translation: {
        appName: "Enterprise AI Banking",
        dashboard: "डैशबोर्ड",
        documents: "दस्तावेज़",
        loans: "ऋण पात्रता",
        assistant: "AI सहायक",
        applications: "आवेदन",
        analytics: "विश्लेषण",
        alerts: "अलर्ट",
        profile: "प्रोफ़ाइल",
      },
    },
  },
});

export default i18n;
