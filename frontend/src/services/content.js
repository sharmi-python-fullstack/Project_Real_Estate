export const contentText = (settings, key, fallback) => {
  const value = settings?.content?.[key]?.text;
  return typeof value === 'string' && value.trim() ? value : fallback;
};

export const contentImage = (settings, key, fallback = '') => {
  return settings?.content?.[key]?.image_url || fallback;
};
