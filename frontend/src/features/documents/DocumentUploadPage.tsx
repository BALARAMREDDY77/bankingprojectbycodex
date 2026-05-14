import { FileCheck2, UploadCloud } from "lucide-react";
import { useState } from "react";

const documentTypes = [
  ["aadhaar", "Aadhaar"],
  ["pan", "PAN"],
  ["salary_slip", "Salary slip"],
  ["bank_statement", "Bank statement"],
  ["loan_application_pdf", "Loan application PDF"],
];

export function DocumentUploadPage() {
  const [fileName, setFileName] = useState<string>("No file selected");
  const [progress, setProgress] = useState(0);

  function simulateUpload(file?: File) {
    if (!file) return;
    setFileName(file.name);
    setProgress(30);
    window.setTimeout(() => setProgress(70), 400);
    window.setTimeout(() => setProgress(100), 900);
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold">Document upload</h1>
        <p className="mt-1 text-sm text-muted-foreground">Upload KYC and loan documents for OCR processing.</p>
      </div>
      <section className="grid gap-4 lg:grid-cols-[1fr_360px]">
        <div className="rounded-md border border-border bg-background p-5">
          <label className="block text-sm font-medium">
            Document type
            <select className="mt-2 h-10 w-full rounded-md border border-border px-3">
              {documentTypes.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
          <label className="mt-5 flex min-h-56 cursor-pointer flex-col items-center justify-center rounded-md border border-dashed border-border bg-muted/40 px-4 text-center">
            <UploadCloud className="h-8 w-8 text-primary" />
            <span className="mt-3 text-sm font-medium">Drop file or browse</span>
            <span className="mt-1 text-xs text-muted-foreground">PDF, JPG, PNG up to policy limit</span>
            <input
              className="sr-only"
              type="file"
              accept="application/pdf,image/png,image/jpeg"
              onChange={(event) => simulateUpload(event.target.files?.[0])}
            />
          </label>
          <div className="mt-4 text-sm">{fileName}</div>
          <div className="mt-3 h-2 rounded-full bg-muted">
            <div className="h-2 rounded-full bg-primary transition-all" style={{ width: `${progress}%` }} />
          </div>
        </div>
        <aside className="rounded-md border border-border bg-background p-5">
          <div className="flex items-center gap-2 text-sm font-medium">
            <FileCheck2 className="h-4 w-4 text-primary" />
            Processing pipeline
          </div>
          <ol className="mt-4 space-y-3 text-sm text-muted-foreground">
            <li>Validation and malware scan placeholder</li>
            <li>OCR for scanned PDFs and images</li>
            <li>Metadata extraction and cleanup</li>
            <li>Chunking and embedding preparation</li>
          </ol>
        </aside>
      </section>
    </div>
  );
}
