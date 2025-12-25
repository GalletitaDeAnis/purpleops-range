import "./globals.css";

export const metadata = {
  title: "PurpleOps Range",
  description: "Purple Team + DFIR starter kit",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="mx-auto max-w-5xl px-4 py-8">
          <header className="mb-6 flex items-center justify-between">
            <div>
              <div className="text-xl font-semibold">PurpleOps Range</div>
              <div className="text-sm text-slate-400">ATT&CK scenarios → telemetry → detection → DFIR timeline</div>
            </div>
            <a className="text-sm" href="http://localhost:8080/docs" target="_blank" rel="noreferrer">
              API Docs
            </a>
          </header>
          {children}
          <footer className="mt-10 border-t border-slate-800 pt-4 text-xs text-slate-500">
            Safe purple teaming starter kit — synthetic datasets only.
          </footer>
        </div>
      </body>
    </html>
  );
}
