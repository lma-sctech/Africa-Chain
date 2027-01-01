import Image from "next/image";
import type { WagtailImageRendition } from "@/lib/wagtail";

const passthroughLoader = ({ src }: { src: string }) => src;

export function CmsImage({
  rendition,
  alt,
  credit,
  creditLabel,
  unavailableLabel,
  imageClassName,
}: {
  rendition?: WagtailImageRendition;
  alt?: string;
  credit?: string;
  creditLabel: string;
  unavailableLabel: string;
  imageClassName: string;
}) {
  if (!rendition) {
    return null;
  }
  if ("error" in rendition) {
    return (
      <p className="text-sm text-muted" role="status">
        {unavailableLabel}
      </p>
    );
  }

  return (
    <figure className="space-y-2">
      <Image
        alt={alt ?? rendition.alt}
        className={imageClassName}
        height={rendition.height}
        loader={passthroughLoader}
        src={rendition.full_url}
        unoptimized
        width={rendition.width}
      />
      {credit ? (
        <figcaption className="text-xs text-muted">
          {creditLabel}: {credit}
        </figcaption>
      ) : null}
    </figure>
  );
}
