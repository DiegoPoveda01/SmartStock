import React from 'react';
import { Link, useLocation } from 'react-router-dom';

/**
 * Layout component providing navigation and consistent structure
 */
const Layout = ({ children }) => {
  const location = useLocation();

  const isActive = (path) => {
    if (path === '/' && location.pathname === '/') return true;
    if (path !== '/' && location.pathname.startsWith(path)) return true;
    return false;
  };

  return (
    <div>
      <header className="header">
        <h1>SmartStock</h1>
        <nav className="nav">
          <Link to="/" className={isActive('/') ? 'active' : ''}>
            Dashboard
          </Link>
          <Link to="/products" className={isActive('/products') ? 'active' : ''}>
            Productos
          </Link>
        </nav>
      </header>
      <main className="container">
        {children}
      </main>
    </div>
  );
};

export default Layout;