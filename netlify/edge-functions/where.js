// The desk window's weather: which city is this visitor roughly in?
// Netlify already knows each visitor's approximate location from the visit itself, so nothing goes to an outside
// service. Only latitude and longitude come back, rounded to about 10 km (city level, never an address).
// Nothing is logged or stored. The page passes these to Open-Meteo for the weather there.
export default async (request, context) => {
  const g = context.geo || {};
  const round = v => (typeof v === 'number' && Number.isFinite(v) ? Math.round(v * 10) / 10 : null);
  const lat = round(g.latitude), lon = round(g.longitude);
  return new Response(JSON.stringify(lat === null || lon === null ? {} : { lat, lon }), {
    headers: { 'content-type': 'application/json', 'cache-control': 'private, no-store' },
  });
};

export const config = { path: '/api/where' };
