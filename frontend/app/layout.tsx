import "./globals.css";
export const metadata = { title: "BookMate AI", description: "Universal appointment booking" };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}