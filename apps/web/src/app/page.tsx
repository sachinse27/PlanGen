
import Link from "next/link";
export default function Page(){
  return (
    <main className="mx-auto max-w-2xl p-8">
      <h1 className="text-3xl font-bold">MCAT PlanGen (SQLite)</h1>
      <p className="mt-2 text-gray-600">Turn your notes into Anki decks in minutes.</p>
      <Link href="/dashboard" className="mt-6 inline-block rounded bg-black px-4 py-2 text-white">Open App</Link>
    </main>
  );
}
