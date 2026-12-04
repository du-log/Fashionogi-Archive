import { Link, useNavigate } from "react-router-dom";
import UserCollapse from "./UserCollapse";
import SearchBarComboBox from "./SearchBarComboBox";
import { Moon, Sun } from "lucide-react";
import Notifications from "./Notifications";
import SessionRefresh from "./SessionRefresh";
//import logo from "../../assets/logo.svg";

function Navigation( {theme, toggleTheme} : {theme: string, toggleTheme: () => void} ) {
    const navigate = useNavigate();

    return (
        <div className="Navbar grid grid-cols-3 fixed w-full bg-mabi-border-heavy text-mabi-text h-fit border-b border-mabi-border z-100 place-items-center">
                <div className="left relative flex w-full gap-5 items-center justify-end text-md">
                    <Link to='/'><p className={`${theme === 'light' ? 'hover:text-[#FFF]/75' : 'hover:text-mabi-orange'}`}>Home</p></Link>
                    <Link to='/gallery'><p className={`${theme === 'light' ? 'hover:text-[#FFF]/75' : 'hover:text-mabi-orange'}`}>Gallery</p></Link>
                    <Link to='/news'><p className={`${theme === 'light' ? 'hover:text-[#FFF]/75' : 'hover:text-mabi-orange'}`}>News</p></Link>
                    <Link to='/users'><p className={`${theme === 'light' ? 'hover:text-[#FFF]/75' : 'hover:text-mabi-orange'}`}>Users</p></Link>
                </div>
                <div className="middle relative flex w-full justify-center items-center">
                    {/*<img src={logo} className="cursor-pointer" onClick={() => navigate('/')} />*/}
                    <div className="flex flex-col justify-center items-center px-6 py-2 rounded-2xl w-fit bg-[#008000] outline-1 outline-mabi-border cursor-pointer" onClick={() => navigate('/')}>
                        <h2 className="text-2xl italic font-bold text-[#FFF]">Fashionogi Archive</h2>
                        <h5 className="italic text-sm text-[#FFD700]">Discover your Erinn Style</h5>
                    </div>
                </div>
                <div className="right relative flex w-full gap-5 items-center justify-start h-22">
                    <button aria-label="Toggle Theme" onClick={toggleTheme}
                    className="group p-2 h-fit w-fit rounded-lg bg-mabi-surface hover:bg-mabi-surface-muted transition-colors duration-0 flex items-center justify-center outline-1 outline-mabi-border cursor-pointer">
                        {theme === "light" ? (
                            <Moon size={20} className="text-mabi-text-muted group-hover:text-mabi-text" />
                        ) : (
                            <Sun size={20} className="text-mabi-text-muted group-hover:text-mabi-text" />
                        )}
                    </button>
                    <div className="flex flex-col gap-1">
                        <Notifications />
                        <SessionRefresh />
                    </div>
                    <div className={`relative flex place-items-center z-10`}>
                        <UserCollapse />
                        <div className="fixed top-22 z-[-100] flex w-fit justify-center px-4 py-2 bg-mabi-border">
                            <SearchBarComboBox />
                        </div>
                    </div>
                </div>
        </div>
    )
}

export default Navigation;