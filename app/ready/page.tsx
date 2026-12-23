import ReadyView from "./ReadyView";
export const metadata={title:"FPH Ready to Post",robots:{index:false,follow:false,googleBot:{index:false,follow:false}}};
export default function Ready(){
  return <ReadyView mode="posts"/>;
}
