import type { Metadata } from "next";
import { CopilotKit } from "@copilotkit/react-core";
import "@copilotkit/react-ui/styles.css";
import "./globals.css";

export const metadata: Metadata = {
  title: "CopilotKit Demo",
  description: "CopilotKit starter with Python backend",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>
        <CopilotKit runtimeUrl="http://localhost:8000/copilotkit" agent="chat_agent">
          {children}
        </CopilotKit>
      </body>
    </html>
  );
}
