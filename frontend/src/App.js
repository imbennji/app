import "@/App.css";
import Studio from "@/components/Studio";
import { Toaster } from "@/components/ui/sonner";

export default function App() {
  return (
    <div className="App">
      <Studio />
      <Toaster position="bottom-right" theme="dark" />
    </div>
  );
}
