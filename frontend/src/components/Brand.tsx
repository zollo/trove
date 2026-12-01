// The Trove lockup: the gem app icon plus the gradient wordmark (Navi style).
export default function Brand({ size = 30 }: { size?: number }) {
  return (
    <>
      <img className="logo" src="/favicon.svg" width={size} height={size} alt="" aria-hidden="true" draggable={false} />
      <span className="wordmark">Trove</span>
    </>
  );
}
