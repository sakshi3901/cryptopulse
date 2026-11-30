'use client'

import Loginpage from '@/Components/Pages/Landingpage';

const client_id: any = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID

export default function Home() {
  return (
    <div className="flex flex-col flex-1 items-center justify-center font-sans">
      <main className="flex items-center justify-between">
        <div>
          <Loginpage />
        </div>
      </main >
    </div >
  );
}
