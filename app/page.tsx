import {homeCards} from "@/data/homeCategories";
import HomeBrowser from "./HomeBrowser";
export default function Home(){return(<><p className="script" style={{textAlign:"center"}}>Shop the boards</p>
<HomeBrowser cards={homeCards()}/></>)}
