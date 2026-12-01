export default function Brand({ size = 30 }: { size?: number }) {
  return (
    <>
      <img className="logo" src="/favicon.svg" width={size} height={size} alt="" aria-hidden="true" />
      <span className="wordmark">Trove</span>
    </>
  );
}
