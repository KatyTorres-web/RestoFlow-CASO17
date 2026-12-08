import FoodIllustration from "./FoodIllustration";
import {useState} from 'react';import {errorText} from '../services/api';
export const labels={LIBRE:'Libre',OCUPADA:'Ocupada',POR_COBRAR:'Por cobrar',PENDIENTE:'Pendiente',PREPARACION:'En preparación',LISTO:'Listo',CERRADA:'Cerrada'};
export function Status({value}){return <span className={'status '+value}>{labels[value]||value}</span>}
export function useAction(){const [error,setError]=useState(''),[busy,setBusy]=useState(false);async function run(fn){if(busy)return;setBusy(true);setError('');try{await fn()}catch(e){setError(errorText(e))}finally{setBusy(false)}}return {error,busy,run}}
export function Notice({error}){return error?<p className="error" role="alert">{error}</p>:null}
export function Food({ dish }) { return <FoodIllustration dish={dish} />; }
