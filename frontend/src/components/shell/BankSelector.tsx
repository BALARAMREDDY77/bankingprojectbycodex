import { useAppStore } from "@/store/app-store";

const banks = [
  { id: "northstar-bank", name: "Northstar Bank" },
  { id: "axis-enterprise", name: "Axis Enterprise" },
  { id: "urban-coop", name: "Urban Cooperative" },
];

export function BankSelector() {
  const selectedBank = useAppStore((state) => state.selectedBank);
  const setSelectedBank = useAppStore((state) => state.setSelectedBank);

  return (
    <label className="flex items-center gap-2 text-sm text-muted-foreground">
      <span>Bank</span>
      <select
        className="h-9 rounded-md border border-border bg-background px-3 text-sm text-foreground"
        value={selectedBank}
        onChange={(event) => setSelectedBank(event.target.value)}
      >
        {banks.map((bank) => (
          <option key={bank.id} value={bank.id}>
            {bank.name}
          </option>
        ))}
      </select>
    </label>
  );
}
