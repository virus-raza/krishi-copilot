import { createBrowserRouter } from "react-router-dom";
import { AppShell } from "@/layouts/AppShell";
import { AskPage } from "@/pages/AskPage";
import { DiagnosisResultPage } from "@/pages/DiagnosisResultPage";
import { HistoryPage } from "@/pages/HistoryPage";
import { HomePage } from "@/pages/HomePage";
import { InsightsPage } from "@/pages/InsightsPage";
import { ProfilePage } from "@/pages/ProfilePage";

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppShell />,
    children: [
      {
        index: true,
        element: <HomePage />,
      },
      {
        path: "history",
        element: <HistoryPage />,
      },
      {
        path: "ask",
        element: <AskPage />,
      },
      {
        path: "diagnosis/:sessionId",
        element: <DiagnosisResultPage />,
      },
      {
        path: "insights",
        element: <InsightsPage />,
      },
      {
        path: "profile",
        element: <ProfilePage />,
      },
    ],
  },
]);
