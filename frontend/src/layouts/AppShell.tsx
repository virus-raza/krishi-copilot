import { Outlet } from "react-router-dom";
import { BottomNav } from "@/components/navigation/BottomNav";

export function AppShell() {
  return (
    <main className="min-h-screen bg-background text-foreground">
      <div className="mx-auto flex min-h-screen w-full max-w-md flex-col">
        <div className="flex-1 px-4 pb-24 pt-5">
          <Outlet />
        </div>
        <BottomNav />
      </div>
    </main>
  );
}
