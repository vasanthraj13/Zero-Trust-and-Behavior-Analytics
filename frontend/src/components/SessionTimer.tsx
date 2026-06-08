import React, { useEffect, useState } from 'react'

export default function SessionTimer(){
  const [seconds, setSeconds] = useState(0)
  useEffect(()=>{
    const id = setInterval(()=> setSeconds((s: number)=>s+1), 1000)
    return ()=> clearInterval(id)
  },[])
  return <div>Session time: {Math.floor(seconds/60)}m {seconds%60}s</div>
}
