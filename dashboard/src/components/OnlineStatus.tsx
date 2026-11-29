import { relativeExpiryDate } from "@/lib/date";

type OnlineStatusProps = {
  lastOnline: string | null;
};

const convertDateFormat = (lastOnline: string | null): number | null => {
  if (!lastOnline) {
    return null;
  }
  const date = new Date(lastOnline + "Z");
  return Math.floor(date.getTime() / 1000);
};

export const OnlineStatus = ({ lastOnline }: OnlineStatusProps) => {
  // eslint-disable-next-line react-hooks/purity -- "now" must be taken at each render so the label reflects live freshness; hoisting it into state would change behavior
  const currentTimeInSeconds = Math.floor(Date.now() / 1000);
  const unixTime = convertDateFormat(lastOnline);

  const timeDifferenceInSeconds = unixTime ? currentTimeInSeconds - unixTime : null;
  const dateInfo = unixTime
    ? relativeExpiryDate(unixTime)
    : { status: "", time: "Not Connected Yet" };

  return (
    <span className="ml-2 inline-block text-xs font-medium text-muted">
      {timeDifferenceInSeconds && timeDifferenceInSeconds <= 60
        ? "Online"
        : timeDifferenceInSeconds
          ? `${dateInfo.time} ago`
          : dateInfo.time}
    </span>
  );
};
