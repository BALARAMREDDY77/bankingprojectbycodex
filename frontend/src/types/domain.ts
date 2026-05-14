export type Bank = {
  id: string;
  name: string;
};

export type Alert = {
  id: string;
  severity: "low" | "medium" | "high" | "critical";
  status: "open" | "acknowledged" | "resolved";
  message: string;
};

export type ApplicationProgress = {
  label: string;
  status: "complete" | "current" | "upcoming";
};
