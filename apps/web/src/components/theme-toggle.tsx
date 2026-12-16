"use client";

import { useTheme } from "@/components/theme-provider";
import { Sun, Moon, Monitor } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuTrigger,
  DropdownMenuItem,
} from "@/components/ui/dropdown-menu";

export function ThemeToggle() {
  const { theme, setTheme, resolvedTheme } = useTheme();

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button
          variant="ghost"
          size="icon"
          className="gap-2"
          aria-label="Toggle theme"
        >
          <ThemeIcon resolvedTheme={resolvedTheme} />
          <span className="sr-only">Toggle theme</span>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-40 p-2">
        <div className="flex flex-col gap-1">
          <DropdownMenuItem
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${
              theme === "light"
                ? "bg-primary text-on-primary"
                : "text-foreground hover:bg-muted"
            }`}
            onClick={() => setTheme("light")}
            aria-pressed={theme === "light"}
          >
            <Sun className="h-4 w-4" />
            Light
          </DropdownMenuItem>
          <DropdownMenuItem
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${
              theme === "dark"
                ? "bg-primary text-on-primary"
                : "text-foreground hover:bg-muted"
            }`}
            onClick={() => setTheme("dark")}
            aria-pressed={theme === "dark"}
          >
            <Moon className="h-4 w-4" />
            Dark
          </DropdownMenuItem>
          <DropdownMenuItem
            className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${
              theme === "system"
                ? "bg-primary text-on-primary"
                : "text-foreground hover:bg-muted"
            }`}
            onClick={() => setTheme("system")}
            aria-pressed={theme === "system"}
          >
            <Monitor className="h-4 w-4" />
            System
          </DropdownMenuItem>
        </div>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

function ThemeIcon({ resolvedTheme }: { resolvedTheme: "light" | "dark" }) {
  if (resolvedTheme === "dark") {
    return <Moon className="h-4 w-4" />;
  }
  return <Sun className="h-4 w-4" />;
}
