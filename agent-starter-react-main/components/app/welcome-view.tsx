import { Button } from '@/components/ui/button';

function WelcomeImage() {
  return (
    <img
      src="/arc-reactor-removebg-preview.png"
      alt="Welcome Image"
      width={256}
      height={256}
      className="mb-4 object-contain animate-[spin_25s_linear_infinite]"
    />
  );
}

interface WelcomeViewProps {
  startButtonText: string;
  onStartCall: () => void;
}

export const WelcomeView = ({
  startButtonText,
  onStartCall,
  ref,
}: React.ComponentProps<'div'> & WelcomeViewProps) => {
  return (
    <div ref={ref}>
      <section className="bg-transparent flex flex-col items-center justify-center text-center">
        <WelcomeImage />

        <p className="text-slate-100 max-w-prose pt-1 leading-6 font-medium drop-shadow-[0_2px_4px_rgba(0,0,0,0.8)]">
          Chat live with your voice AI agent
        </p>

        <Button
          size="lg"
          onClick={onStartCall}
          className="mt-6 w-64 rounded-full font-mono text-xs font-bold tracking-wider uppercase bg-[#00f0ff] text-[#010813] hover:bg-[#38bdf8] shadow-[0_0_20px_rgba(0,240,255,0.5)] transition-all duration-300 hover:scale-105 hover:shadow-[0_0_30px_rgba(0,240,255,0.8)]"
        >
          {startButtonText}
        </Button>
      </section>


    </div>
  );
};
