import Link from 'next/link';

export default function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="bg-gray-900 text-gray-300">
      {/* Main Footer */}
      <div className="max-w-7xl mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Brand */}
          <div>
            <div className="flex items-center gap-2 mb-4">
              <div className="w-8 h-8 rounded-lg bg-[#0078D4] flex items-center justify-center">
                <span className="text-white font-bold">S</span>
              </div>
              <div>
                <h3 className="font-bold text-white">Serenity Research Labs</h3>
                <p className="text-xs text-gray-400">Purity Above All</p>
              </div>
            </div>
            <p className="text-sm text-gray-400">
              99%+ Research-Grade Peptides for Laboratory Use
            </p>
          </div>

          {/* Links */}
          <div>
            <h4 className="text-white font-semibold mb-4">Products</h4>
            <ul className="space-y-2">
              <li>
                <Link href="/products" className="text-gray-400 hover:text-[#00B4D8] transition-colors">
                  All Products
                </Link>
              </li>
              <li>
                <Link href="/products" className="text-gray-400 hover:text-[#00B4D8] transition-colors">
                  Recovery Peptides
                </Link>
              </li>
              <li>
                <Link href="/products" className="text-gray-400 hover:text-[#00B4D8] transition-colors">
                  Growth Peptides
                </Link>
              </li>
            </ul>
          </div>

          {/* Support */}
          <div>
            <h4 className="text-white font-semibold mb-4">Support</h4>
            <ul className="space-y-2">
              <li>
                <Link href="/faq" className="text-gray-400 hover:text-[#00B4D8] transition-colors">
                  FAQ
                </Link>
              </li>
              <li>
                <Link href="/contact" className="text-gray-400 hover:text-[#00B4D8] transition-colors">
                  Contact
                </Link>
              </li>
              <li>
                <a href="#" className="text-gray-400 hover:text-[#00B4D8] transition-colors">
                  Privacy Policy
                </a>
              </li>
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h4 className="text-white font-semibold mb-4">Contact</h4>
            <ul className="space-y-2">
              <li className="text-sm text-gray-400">
                <a href="mailto:support@serenityresearchlabs.com" className="hover:text-[#00B4D8] transition-colors">
                  support@serenityresearchlabs.com
                </a>
              </li>
              <li className="text-sm text-gray-400">
                <span>Response time: 24-48 hours</span>
              </li>
            </ul>
          </div>
        </div>

        {/* Trust Badges */}
        <div className="border-t border-gray-700 pt-8 mb-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="flex items-center gap-2 text-sm">
              <span className="text-[#00B4D8]">✓</span>
              <span>Third-Party Tested</span>
            </div>
            <div className="flex items-center gap-2 text-sm">
              <span className="text-[#00B4D8]">✓</span>
              <span>99%+ Purity Guaranteed</span>
            </div>
            <div className="flex items-center gap-2 text-sm">
              <span className="text-[#00B4D8]">✓</span>
              <span>USA Shipping</span>
            </div>
            <div className="flex items-center gap-2 text-sm">
              <span className="text-[#00B4D8]">✓</span>
              <span>COA With Every Order</span>
            </div>
          </div>
        </div>

        {/* Disclaimer */}
        <div className="bg-gray-800 rounded-lg p-4 mb-8 text-xs text-gray-300 border border-gray-700">
          <p className="font-semibold text-white mb-2">Research Use Only Disclaimer</p>
          <p>
            All products are sold for research and laboratory use only. These products are NOT intended for human consumption or medical use. All customers must be 18 years or older to purchase. These statements have not been evaluated by any regulatory body. Nothing on this website is intended to diagnose, treat, prevent, or cure any disease.
          </p>
        </div>
      </div>

      {/* Bottom Bar */}
      <div className="border-t border-gray-700">
        <div className="max-w-7xl mx-auto px-4 py-6 flex items-center justify-between text-sm">
          <p>&copy; {currentYear} Serenity Research Labs. All rights reserved.</p>
          <p>serenityresearchlabs.com</p>
        </div>
      </div>
    </footer>
  );
}
