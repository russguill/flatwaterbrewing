// Yeast strains Russ uses, matching his "Yeast Inventory" Google Sheet (Sheet1 and Retired).
// Names and links come from each lab's own product page. A beer points here with `yeastStrain`.
export type Yeast = { lab: string; strain: string; name: string; url: string };

export const yeasts: Record<string, Yeast> = {
  WLP001: { lab: 'White Labs', strain: 'WLP001', name: 'California Ale Yeast®', url: 'https://www.whitelabs.com/yeast-single?id=101&type=YEAST' },
  WLP036: { lab: 'White Labs', strain: 'WLP036', name: 'Dusseldorf Alt Ale Yeast', url: 'https://www.whitelabs.com/yeast-bank/wlp036-d-sseldorf-alt-ale-yeast' },
  WLP066: { lab: 'White Labs', strain: 'WLP066', name: 'London Fog Ale Yeast®', url: 'https://www.whitelabs.com/yeast-bank/wlp066-london-fog-ale-yeast' },
  WLP833: { lab: 'White Labs', strain: 'WLP833', name: 'German Bock Lager Yeast', url: 'https://www.whitelabs.com/yeast-bank/wlp833-german-bock-lager-yeast' },
  WLP028: { lab: 'White Labs', strain: 'WLP028', name: 'Edinburgh/Scottish Ale Yeast', url: 'https://www.whitelabs.com/yeast-single?id=118&type=YEAST' },
  WLP029: { lab: 'White Labs', strain: 'WLP029', name: 'Kölsch Ale Yeast', url: 'https://www.whitelabs.com/yeast-single?id=119&type=YEAST' },
  WLP860: { lab: 'White Labs', strain: 'WLP860', name: 'Munich Lager Yeast', url: 'https://www.whitelabs.com/yeast-bank/wlp860-munich-helles-lager-yeast' },
  L09: { lab: 'Imperial', strain: 'L09', name: 'Que Bueno', url: 'https://www.imperialyeast.com/yeast-strains/que-bueno' },
  'W-34/70': { lab: 'Fermentis', strain: 'W-34/70', name: 'SafLager™ W-34/70', url: 'https://fermentis.com/en/product/saflager-w-34-70/' },
};

// Skips the strain code when the product name already includes it (SafLager™ W-34/70).
export const yeastLabel = (y: Yeast) => (y.name.includes(y.strain) ? `${y.lab} ${y.name}` : `${y.lab} ${y.strain} ${y.name}`);
