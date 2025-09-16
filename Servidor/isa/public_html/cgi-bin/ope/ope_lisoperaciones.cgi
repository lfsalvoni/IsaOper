#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Sucursal;
use Std::HTMLObject;
use Tango::Recibo;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $id_programa="lisoperaciones";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $id_sucursal_input	= $param->getparam("id_sucursal");
my $id_operacion_input	= $param->getparam("id");
my $id_puerto_input		= $param->getparam("puerto");
my $action				= $param->getparam("action");

if (!($action))
	{$action = "filtros";}

# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();

my $txt_errores = "";
my $arreglooperaciones ;
my $cantoperaciones = 0;

($action, $txt_errores)=&ValidoInput($conexionbd->conexion(), $action);

&PresentoPantalla($action, $txt_errores);
	
exit 1;

sub PresentoPantalla{
	my $action 		= shift;
	my $txt_errores = shift;
	my $p_listado	= shift;
	
	#===== ARMO FORMULARIO
	my $pantalla = "";

	if ($action eq "filtros")
		{
			my $tempform = Std::Template->new();
			
			$tempform->setruta($Ope::Config::formlisoperaciones);
			$tempform->setheaderhtml(0);
		
			my $camposform;
			my $validaciones="";
					
			#==== Cotizacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','id_operacion');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='5';
			$atributos->{'maxlength'}='5';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','natural');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'id_operacion'}	= $campoaux->gethtml();

			#==== Nro de operacion
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro_ext_operacion');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='6';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro_ext_operacion'}	= $campoaux->gethtml();

			$Std::Config::debugging_digikol->ShowOnDebug('Usuario: ' . $usuario->getProperty('id_usuario') . '  <br>');   

			my $sucursal_aux = Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal_input); 
			($camposform->{'id_sucursal'},$camposform->{'cliente'},$camposform->{'script_combos'})= $sucursal_aux->armoComboSucursalesClientes(
																						 $forminput->getfield('id_sucursal')
																						,$forminput->getfield('id_cliente'),
																						'id_sucursal', 'cliente', 'lis_operaciones',
																						$usuario->getProperty('id_usuario'),
																						' AND isuc.id_sucursal in ( 1, 7 ,10)' );   ## agregué esta condic. x temas  de performan. No hay operaciones de otras sucursales.
			#my $v_combo_clientes 	= Std::ComboTabla->new($conexionbd->conexion(),'cliente', $Tango::Config::tablaclientes , $Tango::Config::campo_id_cliente , $Tango::Config::campo_desc_cliente, $forminput->getfield('cliente'),'','');
			my $v_combo_buques 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', 'isa_buques' , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');
			my $v_combo_puertos		= Std::ComboTabla->new($conexionbd->conexion(),'puerto', "isa_puertos 
																								WHERE id_pais = 'AR' 
																								   AND id_estado = 'OK' ",
																							   'id_puerto', 'descripcion', $forminput->getfield('puerto'),'','');
			my $v_combo_estados 	= &ArmoComboEstados('estados', $forminput->getfield('id_estado'));
			my $v_combo_listado		= &armocombolistado('tipolistado',$forminput->getfield('tipolistado'));			
			my $v_combo_salida		= &armocombosalida('salida',    $forminput->getfield('salida'));
			my $v_combo_cofco		= &armocomboSN('cofco',$forminput->getfield('cofco'));
			
			
			my $grupo_usuario = $usuario->getGrupoUsuario(); 
			
			$camposform->{'cofco'} = '';
			
			if ($grupo_usuario eq 'admdis' or $grupo_usuario eq 'adm' ){
				my $v_combo_cofco		= &armoComboCofco('cofco',$forminput->getfield('cofco'));
				$camposform->{'cofco'} .= '<tr>
								<td class="celdatextoresaltado">Cofco:</td>
								<td colspan="4" class="celdatextoresaltado">';
				$camposform->{'cofco'} .= $v_combo_cofco->gethtml('Y');
				$camposform->{'cofco'} .= '</td>
											</tr>';
			}
			
			$camposform->{'buque'}	        = $v_combo_buques->gethtml('Y');
			$camposform->{'puerto'}	        = $v_combo_puertos->gethtml('Y');
			#$camposform->{'cliente'}        = $v_combo_clientes->gethtml('Y');
			$camposform->{'estados'}        = $v_combo_estados->gethtml('Y');
			$camposform->{'tipolistado'}    = $v_combo_listado->gethtml('Y');
			$camposform->{'salida'}    		= $v_combo_salida->gethtml();
			
			## lo agregué 051123 MMQT x cambio server
			#==== Campo ultimas operaciones
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','checkbox');
			$campoaux->setproperty('name','ultimas');
			$campoaux->setproperty('value','1');				
			my $atributos=undef;
			$atributos->{'maxlength'}='10';
			$campoaux->setproperty('checked',1);
			$campoaux->setproperty('atributos',$atributos);
			$camposform->{'ultimas'} = $campoaux->gethtml();
			
			$camposform->{'txt_errores'}	= $txt_errores;			

			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Listar Operaciones');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$camposform->{'action_form'}	= $Ope::Config::cgilisoperaciones . "?action=listar";

			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
		
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
		}	
	elsif ($action eq "listar")
		{			
		    
		    ($arreglooperaciones, $cantoperaciones) = ObtengoInfoCabOperacion($forminput);
            if ( $forminput->getfield('salida') eq "PT")
				{$pantalla=&listoOperaciones($arreglooperaciones, $cantoperaciones, $forminput->getfield('id_sucursal'));}
			else  
			    {$pantalla=&ImprimoListadoOperaciones($arreglooperaciones, $cantoperaciones, $forminput->getfield('id_sucursal'));}
			}
	else
		{ $pantalla = "Acción Inválida";}
	
	if ($action eq "listar" and $forminput->getfield('salida') eq "EX") {
	
	    print $pantalla ;

	} else {
	
    	#===== ARMO PANTALLA

	    my $mensaje = Seg::Mensaje->new($conexionbd->conexion());

	    $mensaje->setusuario($usuario);
    	$mensaje->settitulo('Listados de Operaciones');
    	$mensaje->setcuerpo($pantalla);
    	$mensaje->mostrar();
    }
  return 1;
}

sub armocomboSN{
	my $campo_reclamo	= shift;
	my $rec_selected 	= shift;
	
	my $comoinicio_fin= Std::ComboOpciones->new($campo_reclamo,$rec_selected);
	
	$comoinicio_fin->addopcion('N','No');
	$comoinicio_fin->addopcion('Y','Yes');
	

	return $comoinicio_fin;
}

sub armocombolistado{
	my $tipolistado     	= shift;
	my $listado_selected 	= shift;
	
	if (!$listado_selected)
		{$listado_selected = "OP";}
		
	my $combolistado= Std::ComboOpciones->new($tipolistado,$listado_selected);
	
	$combolistado->addopcion('NORMAL'   ,'Normal');
	$combolistado->addopcion('DOX'  	,'Documentación');
		
	return $combolistado;
}

sub armocombosalida{
	my $salida     	= shift;
	my $salida_selected 	= shift;
	
	if (!$salida_selected)
		{$salida_selected = "PT";}
		
	my $combosalida= Std::ComboOpciones->new($salida,$salida_selected);
	
	$combosalida->addopcion('PT'   ,'PANTALLA');
	$combosalida->addopcion('EX'  ,'EXCEL');
	
	return $combosalida;
}

sub ImprimoListadoOperaciones(){
    
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $id_sucursal			= shift;
    
 
    my $txt_listado     = "";
    my $sep_campo		= "\t";
	my $sep_registro	= "\n";
	
	
    $txt_listado    .= armoEncabezadoExcel($sep_campo, $sep_registro, $id_sucursal );
	$txt_listado    .= $sep_registro;
	
	for (my $x_operacion=0; $x_operacion<$cantoperaciones; $x_operacion++)
	 { 	
		my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operacion]{'id_operacion'});
	   
	   $txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_sucursal'}   . $sep_campo;
	   if ($id_sucursal ne '7' and  $id_sucursal ne '10')
	   {
		   $txt_listado	.= $operacionaux->getProperty('id_operacion')           	. $sep_campo;
	   }
	   $txt_listado	.= $operacionaux->getProperty('nro_ext_operacion')      	. $sep_campo;
       $txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_buque'}  	. $sep_campo;
       $txt_listado	.= $arreglooperaciones->[$x_operacion]{'nombre_cliente'}    . $sep_campo;
       my $fecha_estado = Std::Fecha->new($arreglooperaciones->[$x_operacion]{'fecha'});
       $txt_listado    .= $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operacion]{'estado'}) . " (" . $arreglooperaciones->[$x_operacion]{'fecha'} . ")" . $sep_campo;
	   if ($id_sucursal eq '7' or $id_sucursal eq '10')
	   {
			$txt_listado	.= $arreglooperaciones->[$x_operacion]{'descripcion'} . $sep_campo;
			$txt_listado	.= $arreglooperaciones->[$x_operacion]{'fecha_salida_real'}    . $sep_campo;	
	   }
	   
		$txt_listado	.= $sep_registro;
	}
   	
   $txt_listado	.= $sep_registro;	
    		
   return $txt_listado;
    	
	
}
sub armoEncabezadoExcel {
	my $p_sep_campo     =    shift;
	my $p_sep_registro  =    shift;
	my $id_sucursal		= 	 shift;
	
	

	my $txt_encabezado = "";
	
	$txt_encabezado .= "Content-type: application/vnd.ms-excel\n";
	$txt_encabezado .= "Content-Disposition: attachment;filename=operaciones.xls\n\n";

    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_campo . "OPERACIONES"   . $p_sep_campo ;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= $p_sep_registro;
    $txt_encabezado .= "Sucursal"	 	    . $p_sep_campo ;
	if ($id_sucursal ne '7' and $id_sucursal ne '10')
	{
		$txt_encabezado .= "Id Cotización"	    . $p_sep_campo ;
	}	
	$txt_encabezado .= "Nro. Operación"	    . $p_sep_campo ;
	$txt_encabezado .= "Buque"	        	. $p_sep_campo ;
	$txt_encabezado .= "Cliente"	        . $p_sep_campo ;
	$txt_encabezado .= "Estado"	        	. $p_sep_campo ;
	if ($id_sucursal eq '7' or $id_sucursal eq '10')
	{
		$txt_encabezado .= "Puerto"	        . $p_sep_campo ;
		$txt_encabezado .= "Zarpada"	        	. $p_sep_campo ;
	}
	
	return $txt_encabezado;		
}


sub ObtengoInfoCabOperacion()
{
     my $forminput   = shift;
     
     my $fechaaux = Std::Fecha->new();
     
    my $queryst = "";
    
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$forminput->getfield('id_sucursal'));
			
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";
			
			$queryst.="SELECT ";
			$queryst.=" " . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
			$queryst.=" " . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
			$queryst.=" isa_operaciones_evolucion.id_estado as estado, ";
			$queryst.= $fechaaux->getSqlServerSelect('isa_operaciones_evolucion.fecha', 'fecha') . ", ";
			$queryst.=" isa_sucursales.nombre_sucursal as nombre_sucursal, ";
			$queryst.=" isa_buques.id_buque 	as codigo_buque, ";
			$queryst.=" isa_buques.nombre 		as nombre_buque, ";
			$queryst.=" op.* ";
			if ($forminput->getfield('id_sucursal') eq '7' or $forminput->getfield('id_sucursal') eq '10')
			{
				$queryst.=" , pu3.descripcion , " . $fechaaux->getSqlServerSelect('pu3.fecha_salida_real', 'fecha_salida_real') ." ";
			}	
			$queryst.=" FROM  isa_sucursales, " . $tabla . $Tango::Config::tablaclientes . ", isa_operaciones_evolucion, isa_operaciones_cab op  ";
			$queryst.="		  LEFT JOIN isa_buques ON ( op.id_buque = isa_buques.id_buque ) ";			
			if ($forminput->getfield('id_sucursal') eq '7' or $forminput->getfield('id_sucursal') eq '10')
			{
				$queryst.=" 	 INNER JOIN ( select pu.*, ip.descripcion 
                                                      from  isa_operaciones_puertos pu , isa_puertos ip
                                                      where pu.parada = (  select max(parada ) 
                                                                                        from isa_operaciones_puertos p4 
                                                                                        where p4.fecha_salida_real = ( select max( fecha_salida_real )
                                                                                                                                       from isa_operaciones_puertos p5
                                                                                                                                             where p5.id_operacion = pu.id_operacion ) 
                                                                                        and p4.id_operacion = pu.id_operacion
                                                                          ) 
                                                      AND ip.id_puerto = pu.id_puerto
                                               ) pu3 ON op.id_operacion = pu3.id_operacion 
																								 ";
			}
			$queryst.=" WHERE op.id_cliente		= " . $Tango::Config::campo_id_cliente;
			$queryst.="  AND op.id_sucursal	= isa_sucursales.id_sucursal ";
			$queryst.="  AND op.id_sucursal	= " . $forminput->getfield('id_sucursal');
			$queryst.="  AND op.id_operacion	= isa_operaciones_evolucion.id_operacion ";
			$queryst.="  AND isa_operaciones_evolucion.fecha = (SELECT MAX(fecha) ";
			$queryst.="  										  FROM isa_operaciones_evolucion evo ";
			$queryst.="  										  WHERE op.id_operacion = evo.id_operacion) ";
			
			if ($forminput->getfield('estados') ne "")
				{$queryst.="  AND isa_operaciones_evolucion.id_estado = '" . $forminput->getfield('estados') . "' " ;}
			
			if ($forminput->getfield('tipolistado') ne "")
				{$queryst.="  AND op.tipo = '" . $forminput->getfield('tipolistado') . "' " ;}			
			
			if ($forminput->getfield('id_operacion') ne "")
				{$queryst.="  AND op.id_operacion = " . $forminput->getfield('id_operacion');}
			
			 if ($forminput->getfield('cofco') ne "")
				 {$queryst.="  AND op.cofco = '" . $forminput->getfield('cofco') . "' ";}	

			if ($forminput->getfield('nro_ext_operacion') ne "")
				{$queryst.="  AND op.nro_ext_operacion like '%" . $forminput->getfield('nro_ext_operacion') . "' ";}
							
			if ($forminput->getfield('buque') ne "")
				{$queryst.="  AND op.id_buque = " . $forminput->getfield('buque');}

			if ($forminput->getfield('cliente') ne "" and $forminput->getfield('cliente') ne  '0')
				{$queryst.="  AND op.id_cliente = " . $forminput->getfield('cliente');}
			
			if ($forminput->getfield('puerto') )
				{$queryst.="  AND  EXISTS  
									(SELECT 1  
										FROM isa_operaciones_puertos p  
										WHERE p.id_operacion = op.id_operacion
										AND  p.id_puerto = '" . $forminput->getfield('puerto')  . "' )" ;
				}	

		if ($forminput->getfield('ultimas') eq "1"){
				##el check ultimas (tildado por defecto) trae operaciones de los ultimos 2 años				
				
				(my $sec,my $min,my $hour,my $mday,my $mon,my $year,my $wday,my $yday,my $isdst) = localtime();
				##obtengo el año actual
				$year = 1900 + $year;
				
				#le resto 2 años
				my $year_desde = $year - 2;
				
				#seteo la fecha desde
				my $fecha_desde = $year_desde."-01-01";
				
				$queryst.="  AND ( isa_operaciones_evolucion.fecha >= '".$fecha_desde."' OR nro_ext_operacion in ('O99999','N99999','ILS999','099999','077777') ) ";
			}
	## Se agrega este substring para que liste las operaciones por año y numero...sino las va intercalando.
	$queryst.=" ORDER BY substring( op.nro_ext_operacion, 5,2) + substring(op.nro_ext_operacion, 1,4) DESC ";
    			
	$Std::Config::debugging_digikol->ShowOnDebug('Listado Gestion query: ' . $queryst . '  <br>');                         
	my $queryoperaciones	= Std::Query->new($conexionbd->conexion());
	$queryoperaciones->querymultiple($queryst);
	my $arreglooperaciones	= $queryoperaciones->getfilas();		   
	my $cantoperaciones		= $queryoperaciones->getcantfilas();
	
	
	return ($arreglooperaciones, $cantoperaciones);  
}    
 
###########################################
# Listado Completo de las Operaciones
###########################################
sub listoGestionOperaciones(){


    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
    
    my $listado_html	="";		
	$listado_html .= "<table border=1 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
		
	#==== Header de la Columna Nro. Operacion
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Fecha de Partida
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_fecha_partida');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fecha.Partida');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Total Proformado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_proformado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Proformado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
    #==== Header de la Columna Total Ajustado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_ajustado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Ajustado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Pagado a proveedores
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_pagado_proveedores');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Fact. de proveedores');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna PRO-PRC
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_pro_prc');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','PRO-PRC');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Cobrado de Clientes
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_recibos');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Adel. de Clientes');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna O/Ps
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_ops');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Pagos Realizados');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna N/Cs
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_total_ncs');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','N/Cs');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	
	#==== Header de la Columna Liquidado
#	my $tag = Std::HTMLObject->new();	
#	$tag->setproperty('tipo','celda');
#	$tag->setproperty('name','tit_liquidado');
#	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
#	$tag->setproperty('content','Liquidado');
#	my $atributos=undef;
#	$tag->setproperty('atributos',$atributos);
#	$listado_html.=$tag->gethtml();
#	
	#==== Header de la Columna Saldo
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_saldo');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Saldo');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	
	my $fecha_partida       = "";
	my $op_totales          = "";
	my $numero              = "";
	my $saldo               = 0;
	my $tot_proformado      = 0;
	my $tot_desc_inv_cotiz  = 0;
	my $tot_ajustado        = 0;
	my $tot_desc_inv_real   = 0;
	my $tot_fact_provee     = 0;
	my $importe_adelantado_tot = 0;
	my $tot_adel_cli        = 0;
	my $tot_subtotal        = 0;
	my $tot_liquidado       = 0;
	my $tot_ops             = 0;
	my $tot_ncs             = 0;
	my $tot_saldo           = 0;
	
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
	{
	            $listado_html .= "<tr>\n";
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion(), $arreglooperaciones->[$x_operaciones]{'id_operacion'});
	            $fecha_partida      = $operacionaux->getFechaPartida();
	            
	            $op_totales         = $operacionaux->getTotalImportesOperacion();
	            
	            my $pagado_x_ope    = $operacionaux->GetImportePagadoPorOperacion();
	            
	            my $creditos_x_ope    = $operacionaux->GetImporteNCs();
	            
	            #==== Detalle de la Columna Nro de Operacion
				my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
				if (!$content)
					{$content	= "Sin asignar";}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Buque
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_buque'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				
				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cliente_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_cliente'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Fecha Partida
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','fecha_partida_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content', $fecha_partida);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				
		        #==== Detalle de la Columna Total Proformado
		        $tot_proformado = $tot_proformado + $op_totales->{'total_cotiz'};
		        $numero = Std::Numero->new($op_totales->{'total_cotiz'});
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_cotiz_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();

		        
		        #==== Detalle de la Columna Total Ajustado
		        $tot_ajustado = $tot_ajustado + $op_totales->{'total_real'};
		        $numero = Std::Numero->new($op_totales->{'total_real'});
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_real_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();

		        
		        #==== Detalle de la Columna Total Factura de proveedores
		        my $totalFacturasxOpe = $operacionaux->getTotalFacturasxOperacion();
		        $tot_fact_provee = $tot_fact_provee + $totalFacturasxOpe; 
		        $numero = Std::Numero->new($totalFacturasxOpe);
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_facturas_provee' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		        #==== Detalle de la Columna Total PRO-PRC
		        my $importePROPRC = $operacionaux->getImporteAdelProveeOperacion();
		        $importe_adelantado_tot = $importe_adelantado_tot + $importePROPRC;
            	my $numero = Std::Numero->new($importePROPRC);
	            my $content=$numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_pro-prc_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		        my $obj_re= Tango::Recibo->new($conexionbd->conexion());
		        my $imp_adel_cli    = $obj_re->getImporteRecibosAplicados($operacionaux->getProperty('id_operacion'));
		        
		        #==== Detalle de la Columna Total Adelantado Cliente
		        $tot_adel_cli = $tot_adel_cli + $imp_adel_cli;
		        $numero = Std::Numero->new($imp_adel_cli);
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','total_adelantado_cliente_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		        		        
		        #==== Detalle de la Columna O/Ps
		        $tot_ops += $pagado_x_ope;
		        $numero = Std::Numero->new($pagado_x_ope);
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','ops_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		       
		        #==== Detalle de la Columna N/Cs
		        $tot_ncs += $creditos_x_ope;
		        $numero = Std::Numero->new($creditos_x_ope);
		        my $content	= $numero->FormatoNumero('MONEDA');

		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','ncs_' . $x_operaciones);
		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
		        
		         #==== Detalle de la Columna Liquidado
#		        my $obj_preliq= Tango::Preliquidacion->new($conexionbd->conexion());
#		        my $imp_liquidado    = $obj_preliq->getImporteComprobantesAplicados($operacionaux->getProperty('id_operacion'));
#		        $tot_liquidado      = $tot_liquidado + $imp_liquidado;
#		        $numero = Std::Numero->new($imp_liquidado);
#		        my $content	= $numero->FormatoNumero('MONEDA');
#
#		        my $tag = Std::HTMLObject->new();	
#		        $tag->setproperty('tipo','celda');
#		        $tag->setproperty('name','liquidado_' . $x_operaciones);
#		        $tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
#		        $tag->setproperty('content',$content);
#		        my $atributos=undef;
#		        $tag->setproperty('atributos',$atributos);
#		        $listado_html.=$tag->gethtml();
		        
		        #==== Detalle de la Columna Saldo

		        $saldo = $imp_adel_cli - $importePROPRC - $totalFacturasxOpe;
		        $tot_saldo = $tot_saldo + $saldo;
		        $numero = Std::Numero->new($saldo);
		        my $content	= $numero->FormatoNumero('MONEDA');
		        my $nro_estilo = "";
		        if ( $saldo < 0 ){
		            $nro_estilo = $Std::Theme::EstiloCeldaNumeroRojo;
                }else{
                    $nro_estilo = $Std::Theme::EstiloCeldaNumero;
                }    
		        my $tag = Std::HTMLObject->new();	
		        $tag->setproperty('tipo','celda');
		        $tag->setproperty('name','saldo_' . $x_operaciones);
		        $tag->setproperty('clasecss',$nro_estilo);
		        $tag->setproperty('content',$content);
		        my $atributos=undef;
		        $tag->setproperty('atributos',$atributos);
		        $listado_html.=$tag->gethtml();
		        
   				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$operacionaux->getBotonera());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();			 	
		        
		        

	}		
	$listado_html .= "<tr>\n";
	

    if ($cantoperaciones == 0)
	    {$listado_html = "No hay Operaciones.";}
    else
	 { 	
        $listado_html .= "<tr>\n";

		#==== Pie de la Columna Nro
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_nro');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Buque
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_buque');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Cliente
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_cliente');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Fecha Partida
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fecha_partida');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Pie de la Columna Proformado
		my $content="";
		my $numero = Std::Numero->new($tot_proformado);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_proformado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        
        #==== Pie de la Columna Ajustado
		my $content="";
		my $numero = Std::Numero->new($tot_ajustado);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_ajustado');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Facturas de Proveedores
		my $content="";
		my $numero = Std::Numero->new($tot_fact_provee);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_fact_provee');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();


        #==== Pie de la Columna PRO-PRC
		my $content="";
		my $numero = Std::Numero->new($importe_adelantado_tot);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_pro_prc');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Adelando  de Cliente
		my $content="";
		my $numero = Std::Numero->new($tot_adel_cli);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_adel_cli');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

        
        #==== Pie de la Columna O/Ps
		my $content="";
		my $numero = Std::Numero->new($tot_ops);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_ops');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Pie de la Columna N/Cs
		my $content="";
		my $numero = Std::Numero->new($tot_ncs);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_ncs');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
        #==== Pie de la Columna Liquidado
#		my $content="";
#		my $numero = Std::Numero->new($tot_liquidado);
#		$content=$numero->FormatoNumero('MONEDA');
#
#		my $tag = Std::HTMLObject->new();
#		$tag->setproperty('tipo','celda');
#		$tag->setproperty('name','fin_liquidado');
#		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
#		$tag->setproperty('content',$content);
#		my $atributos=undef;
#		$tag->setproperty('atributos',$atributos);
#		$listado_html.=$tag->gethtml();

        #==== Pie de la Columna Saldo
		my $content="";
		my $numero = Std::Numero->new($tot_saldo);
		$content=$numero->FormatoNumero('MONEDA');

		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_saldo');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalNumero);
		$tag->setproperty('content',$content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
		#==== Detalle de la Columna Acciones
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','fin_acciones');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTotalTexto);
		$tag->setproperty('content','');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

	   $listado_html .= "</tr>\n";
	 }	
	 $listado_html .= "</table>\n";		
	return $listado_html;
    
    
}
sub listoOperaciones(){
    
    my $arreglooperaciones  = shift;
    my $cantoperaciones     = shift;
	my $id_sucursal			= shift;
    
    my $listado_html	="";		
	$listado_html .= "<table border=0 cellpadding=2 cellspacing=2 width=\"95%\">\n";
	$listado_html .= "<tr>\n";
	
	if ($id_sucursal ne '7'  and $id_sucursal ne '10')
	{
		#==== Header de la Columna Nro. Cotización
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_id_operacion');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
		$tag->setproperty('content','Id Cotiz.');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	}
	
    #==== Header de la Columna Id
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_nro_ext_operacion');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloNumero);
	$tag->setproperty('content','Nro. Operacion');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna Sucursal
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_sucursal');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Sucursal');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
		
	#==== Header de la Columna Cliente
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_cliente');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Cliente');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Buque
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_buque');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Buque');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	if ( $id_sucursal eq '7'  or $id_sucursal eq '10' )
	{
		#==== Header de la Columna Puerto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_puerto');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Puerto');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna Zarpada
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_zarpada');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Fecha de Zarpada');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
	}

	#==== Header de la Columna Estado
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_estado');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Estado');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	#==== Header de la Columna Acciones
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','tit_acciones');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
	$tag->setproperty('content','Acciones');
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();

	$listado_html .= "</tr>\n";
						
	for (my $x_operaciones=0; $x_operaciones<$cantoperaciones; $x_operaciones++)
			 {
				my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());
				$operacionaux->setProperty('id_operacion',$arreglooperaciones->[$x_operaciones]{'id_operacion'});
				$operacionaux->setProperty('id_estado_actual',$arreglooperaciones->[$x_operaciones]{'estado'});
				
			    $listado_html .= "<tr>\n";
				if ($id_sucursal ne '7'  and $id_sucursal ne '10')
				{
					#==== Detalle de la Columna Id
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','id_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'id_operacion'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				}
				
				#==== Detalle de la Columna Nro externo de la operacion
				my $content	= $arreglooperaciones->[$x_operaciones]{'nro_ext_operacion'};
				if (!$content)
					{$content	= "Sin asignar";}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','nro_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumeroResaltado);
				$tag->setproperty('content',$content);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Sucursal
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','id_sucursal_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_sucursal'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				
				$listado_html.=$tag->gethtml();
				#==== Detalle de la Columna Cliente
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','cliente_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoResaltado);
				$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'nombre_cliente'});
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Buque
				## Si el buque es TBN debo buscar su nombre  en la tabla relacionada con la operacion
				my $v_buque = $arreglooperaciones->[$x_operaciones]{'nombre_buque'} ;
				if ( !$v_buque )
				{
					my $buqueaux	= Ope::Buque->new($conexionbd->conexion());
					$buqueaux->getNombreBuqueCotizacion($arreglooperaciones->[$x_operaciones]{'id_operacion'});
					$v_buque = $buqueaux->getProperty('nombre');
					
				}
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','buque_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$v_buque);
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();
				
				if ( $id_sucursal eq '7' or $id_sucursal eq '10')
				{
					
					#==== Detalle de la Columna Puerto
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','puerto_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'descripcion'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
					
					#==== Detalle de la Columna Zarpada
					my $tag = Std::HTMLObject->new();	
					$tag->setproperty('tipo','celda');
					$tag->setproperty('name','zarpada_' . $x_operaciones);
					$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
					$tag->setproperty('content',$arreglooperaciones->[$x_operaciones]{'fecha_salida_real'});
					my $atributos=undef;
					$tag->setproperty('atributos',$atributos);
					$listado_html.=$tag->gethtml();
				}

				#==== Detalle de la Columna Estado
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','estado_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);

				my $fecha_estado = Std::Fecha->new($arreglooperaciones->[$x_operaciones]{'fecha'});
				$tag->setproperty('content', $operacionaux->getDescEstadoOperacion($arreglooperaciones->[$x_operaciones]{'estado'}) . " (" . $arreglooperaciones->[$x_operaciones]{'fecha'} . ")");
				
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();

				#==== Detalle de la Columna Acciones
				my $tag = Std::HTMLObject->new();	
				$tag->setproperty('tipo','celda');
				$tag->setproperty('name','acciones_' . $x_operaciones);
				$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
				$tag->setproperty('content',$operacionaux->getBotonera());
				my $atributos=undef;
				$tag->setproperty('atributos',$atributos);
				$listado_html.=$tag->gethtml();			 	

			    $listado_html .= "</tr>\n";
			 }

		    $listado_html .= "</table>\n";

			if ($cantoperaciones == 0)
				{$listado_html = "No hay Operaciones.";}
			
	return $listado_html;
		
}
				
sub ValidoInput() {
	my $conexiondb		= shift; 
	my $nextaction		= shift;

	my $txt_errores="";
	
	if ($nextaction eq "alta")
		{
		 $nextaction = 'alta';
		 return $action, $txt_errores;
		}

   return $nextaction, $txt_errores;
}

sub ArmoComboEstados {
	my $estado		= shift;
	my $rec_selected 	= shift;
	
	#if (!$rec_selected)
	#	{$rec_selected = "OC";}
		
	my $combotipo= Std::ComboOpciones->new($estado,$rec_selected);
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('','');
	$combotipo->addopcion('BO',$operacionaux->getDescEstadoOperacion('BO'));
	$combotipo->addopcion('PR',$operacionaux->getDescEstadoOperacion('PR'));
	$combotipo->addopcion('NO',$operacionaux->getDescEstadoOperacion('NO'));
	$combotipo->addopcion('OC',$operacionaux->getDescEstadoOperacion('OC'));
	$combotipo->addopcion('DE',$operacionaux->getDescEstadoOperacion('DE'));
	$combotipo->addopcion('SB',$operacionaux->getDescEstadoOperacion('SB'));
##	$combotipo->addopcion('CU',$operacionaux->getDescEstadoOperacion('CU'));
	$combotipo->addopcion('CE',$operacionaux->getDescEstadoOperacion('CE'));

	return $combotipo;
}

sub armoComboCofco{
	my $campo			= shift;
	my $campo_selected 	= shift;
	
	
	my $comoinicio_fin= Std::ComboOpciones->new($campo,$campo_selected);
	
	$comoinicio_fin->addopcion('N','No');
	$comoinicio_fin->addopcion('O','Owner');
	$comoinicio_fin->addopcion('C','Charterer');
	

	return $comoinicio_fin;
}				   
1;
